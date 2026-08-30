from odoo import api, fields, models

class FactoryMachine(models.Model):
    _name = 'factory.machine'
    _description = 'Factory Machine'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Machine Name', required=True, tracking=True)
    code = fields.Char(string='Machine Code', required=True, copy=False, tracking=True)
    department_id = fields.Many2one('hr.department', string='Department', tracking=True)
    purchase_date = fields.Date(string='Purchase Date')
    manufacturer = fields.Char(string='Manufacturer')
    image_1920 = fields.Image(string='Machine Image', max_width=1920, max_height=1920)

    status = fields.Selection([
        ('running', 'Running'),
        ('maintenance', 'Under Maintenance'),
        ('breakdown', 'Breakdown'),
        ('inactive', 'Inactive'),
    ], string='Status', default='running', required=True, tracking=True)

    active = fields.Boolean(default=True)

    schedule_ids = fields.One2many('maintenance.schedule', 'machine_id', string='Maintenance Schedules')
    request_ids = fields.One2many('maintenance.request', 'machine_id', string='Maintenance Requests')
    breakdown_ids = fields.One2many('machine.breakdown', 'machine_id', string='Breakdowns')

    request_count = fields.Integer(compute='_compute_counts', string='Maintenance Requests Count')
    breakdown_count = fields.Integer(compute='_compute_counts', string='Breakdown Count')

    total_downtime_hours = fields.Float(compute='_compute_downtime', string='Total Downtime (Hrs)', store=True)
    next_maintenance_date = fields.Date(compute='_compute_next_maintenance', string='Next Maintenance Date', store=True)

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Machine Code must be unique!'),
    ]

    @api.depends('request_ids', 'breakdown_ids')
    def _compute_counts(self):
        for machine in self:
            machine.request_count = len(machine.request_ids)
            machine.breakdown_count = len(machine.breakdown_ids)

    @api.depends('breakdown_ids.downtime_hours')
    def _compute_downtime(self):
        for machine in self:
            machine.total_downtime_hours = sum(machine.breakdown_ids.mapped('downtime_hours'))

    @api.depends('schedule_ids.next_date', 'schedule_ids.active')
    def _compute_next_maintenance(self):
        for machine in self:
            dates = machine.schedule_ids.filtered(lambda s: s.active and s.next_date).mapped('next_date')
            machine.next_maintenance_date = min(dates) if dates else False

    def action_view_requests(self):
        self.ensure_one()
        return {
            'name': 'Maintenance Requests',
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.request',
            'view_mode': 'list,form',
            'domain': [('machine_id', '=', self.id)],
            'context': {'default_machine_id': self.id},
        }

    def action_view_breakdowns(self):
        self.ensure_one()
        return {
            'name': 'Breakdowns',
            'type': 'ir.actions.act_window',
            'res_model': 'machine.breakdown',
            'view_mode': 'list,form',
            'domain': [('machine_id', '=', self.id)],
            'context': {'default_machine_id': self.id},
        }

    def action_set_running(self):
        self.write({'status': 'running'})

    def action_set_breakdown(self):
        self.write({'status': 'breakdown'})

    def action_set_maintenance(self):
        self.write({'status': 'maintenance'})

    def action_set_inactive(self):
        self.write({'status': 'inactive'})
