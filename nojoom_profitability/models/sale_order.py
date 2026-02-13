from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    lpo_number = fields.Char(
        string='LPO Number',
        help='Customer Local Purchase Order number',
        tracking=True,
    )
    rp_number = fields.Char(
        string='RP Number',
        help='Customer RP reference number',
        tracking=True,
    )
    site_location = fields.Char(
        string='Site / Location',
        help='Building name, site, or location reference (e.g. Tower B - Business Bay)',
        tracking=True,
    )

    purchase_order_ids = fields.Many2many(
        'purchase.order',
        string='Linked Purchase Orders',
        compute='_compute_purchase_orders',
        help='Purchase Orders linked to this Sales Order via PO lines',
    )
    purchase_order_count = fields.Integer(
        string='Purchase Order Count',
        compute='_compute_purchase_orders',
    )

    total_purchase_cost = fields.Monetary(
        string='Total Purchase Cost',
        compute='_compute_profitability',
        store=True,
        currency_field='currency_id',
        help='Total cost of all linked Purchase Order lines',
    )
    profit_amount = fields.Monetary(
        string='Profit',
        compute='_compute_profitability',
        store=True,
        currency_field='currency_id',
        help='Revenue minus Purchase Cost',
    )
    profit_margin = fields.Float(
        string='Margin (%)',
        compute='_compute_profitability',
        store=True,
        help='Profit as a percentage of Revenue',
    )

    @api.depends('order_line.purchase_line_ids', 'order_line.purchase_line_ids.order_id')
    def _compute_purchase_orders(self):
        for order in self:
            po_lines = order.order_line.mapped('purchase_line_ids')
            purchase_orders = po_lines.mapped('order_id')
            order.purchase_order_ids = purchase_orders
            order.purchase_order_count = len(purchase_orders)

    @api.depends(
        'amount_untaxed',
        'order_line.purchase_line_ids',
        'order_line.purchase_line_ids.price_subtotal',
    )
    def _compute_profitability(self):
        for order in self:
            po_lines = order.order_line.mapped('purchase_line_ids')
            total_cost = sum(po_lines.mapped('price_subtotal'))
            revenue = order.amount_untaxed
            profit = revenue - total_cost
            order.total_purchase_cost = total_cost
            order.profit_amount = profit
            order.profit_margin = (profit / revenue * 100) if revenue else 0.0

    def action_view_purchase_orders(self):
        self.ensure_one()
        purchase_orders = self.purchase_order_ids
        action = self.env['ir.actions.actions']._for_xml_id('purchase.purchase_form_action')
        if len(purchase_orders) == 1:
            action['views'] = [(self.env.ref('purchase.purchase_order_form').id, 'form')]
            action['res_id'] = purchase_orders.id
        else:
            action['domain'] = [('id', 'in', purchase_orders.ids)]
        return action


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    purchase_line_ids = fields.One2many(
        'purchase.order.line',
        'sale_line_id',
        string='Linked PO Lines',
        help='Purchase Order lines linked to this Sales Order line',
    )
