from odoo import api, fields, models

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'request_date desc, id desc'

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default='New')
    machine_id = fields.Many2one('factory.machine', string='Machine', required=True, tracking=True)
    breakdown_id = fields.Many2one('machine.breakdown', string='Related Breakdown')
    schedule_id = fields.Many2one('maintenance.schedule', string='Related Schedule')

    maintenance_type = fields.Selection([
        ('preventive', 'Preventive Maintenance'),
        ('corrective', 'Corrective Maintenance'),
        ('emergency', 'Emergency Repair'),
    ], string='Maintenance Type', default='corrective', required=True, tracking=True)

    priority = fields.Selection([
        ('0', 'Low'),
        ('1', 'Normal'),
        ('2', 'High'),
        ('3', 'Urgent'),
    ], string='Priority', default='1')

    request_date = fields.Datetime(string='Request Date', default=fields.Datetime.now, required=True)
    technician_id = fields.Many2one('hr.employee', string='Technician', tracking=True)
    description = fields.Text(string='Problem Description')

    start_date = fields.Datetime(string='Repair Start')
    end_date = fields.Datetime(string='Repair End')
    duration_hours = fields.Float(string='Duration (Hrs)', compute='_compute_duration', store=True)

    labor_cost = fields.Float(string='Labor Cost')
    spare_part_ids = fields.One2many('maintenance.spare.part', 'maintenance_request_id', string='Spare Parts Used')
    spare_part_cost = fields.Float(compute='_compute_total_cost', string='Spare Part Cost', store=True)
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost', store=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)

    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('maintenance.request') or 'New'
        return super().create(vals_list)

    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        for req in self:
            if req.start_date and req.end_date:
                delta = req.end_date - req.start_date
                req.duration_hours = delta.total_seconds() / 3600.0
            else:
                req.duration_hours = 0.0

    @api.depends('spare_part_ids.subtotal', 'labor_cost')
    def _compute_total_cost(self):
        for req in self:
            req.spare_part_cost = sum(req.spare_part_ids.mapped('subtotal'))
            req.total_cost = req.spare_part_cost + req.labor_cost

    def action_assign(self):
        for req in self:
            req.state = 'assigned'
            req.machine_id.action_set_maintenance()

    def action_start_repair(self):
        for req in self:
            req.write({'state': 'in_progress', 'start_date': fields.Datetime.now()})

    def action_complete(self):
        for req in self:
            req.write({'state': 'done', 'end_date': fields.Datetime.now()})
            req.machine_id.action_set_running()
            if req.breakdown_id:
                req.breakdown_id.action_resolve()

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft'})
