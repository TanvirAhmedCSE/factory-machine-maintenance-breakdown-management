from odoo import api, fields, models

class MaintenanceSparePart(models.Model):
    _name = 'maintenance.spare.part'
    _description = 'Maintenance Spare Part Usage'

    name = fields.Char(string='Spare Part Name', required=True)
    code = fields.Char(string='Part Code')
    maintenance_request_id = fields.Many2one(
        'maintenance.request', string='Maintenance Request',
        required=True, ondelete='cascade')
    quantity = fields.Float(string='Quantity Used', default=1.0, required=True)
    unit_cost = fields.Float(string='Unit Cost', required=True)
    subtotal = fields.Float(string='Subtotal', compute='_compute_subtotal', store=True)

    @api.depends('quantity', 'unit_cost')
    def _compute_subtotal(self):
        for part in self:
            part.subtotal = part.quantity * part.unit_cost
