from odoo import api, fields, models

class CarInfo(models.Model):
    _name = 'car.info'
    _description = 'Car Information & Rental Asset'

    name = fields.Char(string='Car Model Name', required=True)
    no_of_seat = fields.Integer(string='No. of Seats')
    engine_type = fields.Selection([
        ('petrol', 'Petrol'), ('diesel', 'Diesel'), ('electric', 'Electric'), ('hybrid', 'Hybrid'),
    ], string='Engine Type', default='petrol', required=True)
    purchase_date = fields.Date(string='Purchase Date')
    currency_id = fields.Many2one(
        'res.currency', string='Currency', default=lambda self: self.env.company.currency_id.id, required=True
    )
    cost_price = fields.Float(string='Cost Price')
    description = fields.Html(string='Description')
    note = fields.Text(string="Internal Note")
    daily_rental_rate = fields.Float(string='Daily Rental Rate', required=True, default=50.0)
    customer_id = fields.Many2one('res.partner', string='Currently Rented To', readonly=True)
    last_service_date = fields.Date(string="Last Service Date", readonly=True)
    # Service/Maintenance Tracking - NEW O2M Field added
    maintenance_ids = fields.One2many(
        'car.maintenance', 'car_id', string='Maintenance History'
    )

    # Service Count - Now links to the O2M field
    service_count = fields.Integer(string='Service Count', compute='_compute_service_count')

    state = fields.Selection([
        ('available', 'Available'), ('rented', 'Rented Out'), ('in_service', 'Under Service'),
    ], string='Status', default='available', required=True)

    is_available = fields.Boolean(
        string='Is Available?', compute='_compute_is_available', store=True
    )

    @api.depends('state')
    def _compute_is_available(self):
        for record in self:
            record.is_available = (record.state == 'available')

    # FIX 1: UNCOMMENTED, and DEPENDS on the actual One2many field
    @api.depends('maintenance_ids')
    def _compute_service_count(self):
        for car in self:
            # FIX 2: Use the Odoo shortcut to count the O2M records
            car.service_count = len(car.maintenance_ids)

    def action_start_service(self):
        self.ensure_one()
        if self.state != 'rented':
            self.state = 'in_service'
            self.last_service_date = fields.Date.today()
        # ... (notification return)

    def action_end_service(self):
        self.ensure_one()
        self.state = 'available'
        # ... (notification return)

    def action_rent_car(self):
        self.ensure_one()
        # ... (action return)

from odoo import fields, models

class CarMaintenance(models.Model):
    _name = 'car.maintenance'
    _description = 'Car Maintenance Record'
    _rec_name = 'maintenance_type'

    # Core Fields
    car_id = fields.Many2one(
        'car.info',
        string='Car',
        required=True,
        ondelete='cascade'
    )

    date_start = fields.Date(string='Start Date', required=True, default=fields.Date.today)
    date_end = fields.Date(string='Completion Date')

    maintenance_type = fields.Selection([
        ('service', 'Routine Service'),
        ('repair', 'Major Repair'),
        ('inspection', 'Safety Inspection'),
    ], string='Type', required=True, default='service')

    cost = fields.Float(string='Maintenance Cost')

    # Currency Fields
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id.id
    )

