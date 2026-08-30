from odoo import api, fields, models
from dateutil.relativedelta import relativedelta

class MaintenanceSchedule(models.Model):
    _name = 'maintenance.schedule'
    _description = 'Maintenance Schedule'
    _order = 'next_date'

    name = fields.Char(string='Schedule Name', required=True)
    machine_id = fields.Many2one('factory.machine', string='Machine', required=True, ondelete='cascade')
    maintenance_type = fields.Selection([
        ('preventive', 'Preventive Maintenance'),
        ('corrective', 'Corrective Maintenance'),
        ('emergency', 'Emergency Repair'),
    ], string='Maintenance Type', default='preventive', required=True)

    frequency_days = fields.Integer(string='Frequency (Days)', default=30, required=True)
    last_date = fields.Date(string='Last Maintenance Date')
    next_date = fields.Date(string='Next Maintenance Date', compute='_compute_next_date', store=True, readonly=False)
    active = fields.Boolean(default=True)
    note = fields.Text(string='Notes')

    auto_create_request = fields.Boolean(
        string='Auto-Create Request', default=True,
        help='Automatically create a Maintenance Request when this schedule becomes due.')

    @api.depends('last_date', 'frequency_days')
    def _compute_next_date(self):
        for schedule in self:
            if schedule.last_date and schedule.frequency_days:
                schedule.next_date = schedule.last_date + relativedelta(days=schedule.frequency_days)
            elif not schedule.next_date:
                schedule.next_date = fields.Date.context_today(schedule)

    def action_create_maintenance_request(self):
        request_obj = self.env['maintenance.request']
        for schedule in self:
            request_obj.create({
                'machine_id': schedule.machine_id.id,
                'maintenance_type': schedule.maintenance_type,
                'description': 'Scheduled maintenance: %s' % schedule.name,
                'schedule_id': schedule.id,
            })
            schedule.last_date = fields.Date.context_today(schedule)
        return True

    def _cron_check_due_schedules(self):
        today = fields.Date.context_today(self)
        due_schedules = self.search([
            ('active', '=', True),
            ('auto_create_request', '=', True),
            ('next_date', '<=', today),
        ])
        due_schedules.action_create_maintenance_request()
