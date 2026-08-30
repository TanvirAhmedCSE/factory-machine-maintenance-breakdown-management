from odoo import api, fields, models

class MachineBreakdown(models.Model):
    _name = 'machine.breakdown'
    _description = 'Machine Breakdown'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'report_date desc'

    name = fields.Char(string='Reference', required=True, copy=False, readonly=True, default='New')
    machine_id = fields.Many2one('factory.machine', string='Machine', required=True, tracking=True)
    report_date = fields.Datetime(string='Reported On', default=fields.Datetime.now, required=True)
    reported_by = fields.Many2one('res.users', string='Reported By', default=lambda self: self.env.user)
    description = fields.Text(string='Breakdown Description')

    severity = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ], string='Severity', default='medium', tracking=True)

    state = fields.Selection([
        ('reported', 'Reported'),
        ('under_repair', 'Under Repair'),
        ('resolved', 'Resolved'),
    ], string='Status', default='reported', tracking=True)

    resolution_date = fields.Datetime(string='Resolution Date')
    downtime_hours = fields.Float(string='Downtime (Hrs)', compute='_compute_downtime', store=True)

    maintenance_request_ids = fields.One2many('maintenance.request', 'breakdown_id', string='Maintenance Requests')
    maintenance_request_count = fields.Integer(compute='_compute_request_count')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('machine.breakdown') or 'New'
        return super().create(vals_list)

    @api.depends('report_date', 'resolution_date')
    def _compute_downtime(self):
        for breakdown in self:
            if breakdown.report_date and breakdown.resolution_date:
                delta = breakdown.resolution_date - breakdown.report_date
                breakdown.downtime_hours = delta.total_seconds() / 3600.0
            else:
                breakdown.downtime_hours = 0.0

    @api.depends('maintenance_request_ids')
    def _compute_request_count(self):
        for breakdown in self:
            breakdown.maintenance_request_count = len(breakdown.maintenance_request_ids)

    def action_create_maintenance_request(self):
        self.ensure_one()
        self.machine_id.action_set_breakdown()
        self.state = 'under_repair'
        return {
            'name': 'Maintenance Request',
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.request',
            'view_mode': 'form',
            'context': {
                'default_machine_id': self.machine_id.id,
                'default_breakdown_id': self.id,
                'default_maintenance_type': 'emergency',
                'default_description': self.description,
            },
        }

    def action_resolve(self):
        for breakdown in self:
            breakdown.write({
                'state': 'resolved',
                'resolution_date': fields.Datetime.now(),
            })

    def action_view_requests(self):
        self.ensure_one()
        return {
            'name': 'Maintenance Requests',
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.request',
            'view_mode': 'list,form',
            'domain': [('breakdown_id', '=', self.id)],
        }
