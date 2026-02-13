{
    'name': 'Nojoom SO-PO Profitability & Invoice Customization',
    'version': '19.0.1.0.0',
    'category': 'Sales',
    'summary': 'Link Purchase Orders to Sales Orders for profitability tracking with custom invoice format',
    'description': """
        Custom module for Nojoom - Building Material & Facility Management Services.

        Features:
        - LPO Number, RP Number, and Site/Location fields on Sales Orders
        - Link Purchase Order lines to Sales Orders for cost tracking
        - Profitability analysis per Sales Order (revenue vs purchase cost)
        - Profitability dashboard with pivot and graph views
        - Custom invoice PDF showing LPO, RP, and Site/Location references
    """,
    'author': 'Nojoom',
    'depends': ['sale', 'purchase', 'account', 'sale_management'],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/purchase_order_views.xml',
        'views/account_move_views.xml',
        'views/so_profitability_report_views.xml',
        'report/report_invoice.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
