from odoo import api, fields, models


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    sale_order_ids = fields.Many2many(
        'sale.order',
        string='Linked Sales Orders',
        compute='_compute_sale_orders',
        help='Sales Orders linked to this Purchase Order via PO lines',
    )
    sale_order_count = fields.Integer(
        string='Sales Order Count',
        compute='_compute_sale_orders',
    )

    @api.depends('order_line.sale_order_id')
    def _compute_sale_orders(self):
        for order in self:
            sale_orders = order.order_line.mapped('sale_order_id')
            order.sale_order_ids = sale_orders
            order.sale_order_count = len(sale_orders)

    def action_view_sale_orders(self):
        self.ensure_one()
        sale_orders = self.sale_order_ids
        action = self.env['ir.actions.actions']._for_xml_id('sale.action_quotations_with_onboarding')
        if len(sale_orders) == 1:
            action['views'] = [(self.env.ref('sale.view_order_form').id, 'form')]
            action['res_id'] = sale_orders.id
        else:
            action['domain'] = [('id', 'in', sale_orders.ids)]
        return action


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    sale_order_id = fields.Many2one(
        'sale.order',
        string='Sales Order',
        help='The Sales Order this purchase line is linked to',
        index=True,
    )
    sale_line_id = fields.Many2one(
        'sale.order.line',
        string='SO Line',
        help='The specific Sales Order line this purchase is for',
        domain="[('order_id', '=', sale_order_id)]",
        index=True,
    )

    @api.onchange('sale_order_id')
    def _onchange_sale_order_id(self):
        if self.sale_line_id and self.sale_line_id.order_id != self.sale_order_id:
            self.sale_line_id = False
