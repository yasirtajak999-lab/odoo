from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    lpo_number = fields.Char(
        string='LPO Number',
        compute='_compute_nojoom_fields',
        store=True,
        readonly=False,
        help='Customer LPO number (auto-filled from Sales Order)',
    )
    rp_number = fields.Char(
        string='RP Number',
        compute='_compute_nojoom_fields',
        store=True,
        readonly=False,
        help='Customer RP number (auto-filled from Sales Order)',
    )
    site_location = fields.Char(
        string='Site / Location',
        compute='_compute_nojoom_fields',
        store=True,
        readonly=False,
        help='Building/site/location reference (auto-filled from Sales Order)',
    )

    @api.depends('line_ids.sale_line_ids.order_id')
    def _compute_nojoom_fields(self):
        for move in self:
            sale_orders = move.line_ids.sale_line_ids.order_id
            if sale_orders:
                so = sale_orders[0]
                move.lpo_number = so.lpo_number or move.lpo_number
                move.rp_number = so.rp_number or move.rp_number
                move.site_location = so.site_location or move.site_location
            else:
                if not move.lpo_number:
                    move.lpo_number = False
                if not move.rp_number:
                    move.rp_number = False
                if not move.site_location:
                    move.site_location = False
