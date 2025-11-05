from odoo import fields, models

class CarDriver(models.Model):
    _name = 'car.driver'
    _description = 'Driver Info'

    name = fields.Char(string='Driver Name', required=True)
    license_no = fields.Char(string='License Number')
    phone = fields.Char(string='Phone')
    assigned_car_id = fields.Many2one('car.info', string='Assigned Car')
    is_available = fields.Boolean(string='Available', default=True)
