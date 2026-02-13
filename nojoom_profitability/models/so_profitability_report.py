from odoo import fields, models, tools


class SOProfitabilityReport(models.Model):
    _name = 'nojoom.profitability.report'
    _description = 'SO Profitability Report'
    _auto = False
    _order = 'date_order desc'

    sale_order_id = fields.Many2one('sale.order', string='Sales Order', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Customer', readonly=True)
    user_id = fields.Many2one('res.users', string='Salesperson', readonly=True)
    date_order = fields.Date(string='Order Date', readonly=True)
    lpo_number = fields.Char(string='LPO Number', readonly=True)
    rp_number = fields.Char(string='RP Number', readonly=True)
    site_location = fields.Char(string='Site / Location', readonly=True)
    company_id = fields.Many2one('res.company', string='Company', readonly=True)
    currency_id = fields.Many2one('res.currency', string='Currency', readonly=True)

    revenue = fields.Float(string='Revenue', readonly=True)
    purchase_cost = fields.Float(string='Purchase Cost', readonly=True)
    profit = fields.Float(string='Profit', readonly=True)
    margin = fields.Float(string='Margin (%)', readonly=True, group_operator='avg')

    so_line_count = fields.Integer(string='SO Lines', readonly=True)
    po_line_count = fields.Integer(string='PO Lines', readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    so.id AS id,
                    so.id AS sale_order_id,
                    so.partner_id AS partner_id,
                    so.user_id AS user_id,
                    so.date_order::date AS date_order,
                    so.lpo_number AS lpo_number,
                    so.rp_number AS rp_number,
                    so.site_location AS site_location,
                    so.company_id AS company_id,
                    so.currency_id AS currency_id,
                    so.amount_untaxed AS revenue,
                    COALESCE(po_cost.total_cost, 0) AS purchase_cost,
                    so.amount_untaxed - COALESCE(po_cost.total_cost, 0) AS profit,
                    CASE
                        WHEN so.amount_untaxed > 0
                        THEN ((so.amount_untaxed - COALESCE(po_cost.total_cost, 0)) / so.amount_untaxed) * 100
                        ELSE 0
                    END AS margin,
                    (SELECT COUNT(*) FROM sale_order_line sol WHERE sol.order_id = so.id) AS so_line_count,
                    COALESCE(po_cost.po_line_count, 0) AS po_line_count
                FROM sale_order so
                LEFT JOIN (
                    SELECT
                        pol.sale_order_id,
                        SUM(pol.price_subtotal) AS total_cost,
                        COUNT(pol.id) AS po_line_count
                    FROM purchase_order_line pol
                    WHERE pol.sale_order_id IS NOT NULL
                    GROUP BY pol.sale_order_id
                ) po_cost ON po_cost.sale_order_id = so.id
                WHERE so.state IN ('sale', 'done')
            )
        """ % self._table)
