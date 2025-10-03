# -*- coding: utf-8 -*-
{
    'name': 'Customer Loyalty',
    'version': '16.0.1.0.0',
    'category': 'Sales',
    'summary': 'Sistema de fidelidade de clientes com pontos e níveis',
    'description': 'Sistema completo de fidelidade de clientes com carteiras de pontos e níveis automáticos.',
    'author': 'Matheus marques',
    'depends': [
        'base',
        'contacts',
        'sale_management',
        'mail',
        'website',
        'website_sale',
    ],
    'data': [
        'security/loyalty_security.xml',
        'security/ir.model.access.csv',
        'data/mail_template_loyalty.xml',
        'data/cron_loyalty.xml',
        'views/loyalty_wallet_views.xml',
        'views/edit_points_wizard_views.xml',
        'views/res_partner_views.xml',
        'views/product_template_views.xml',
        'views/ecommerce_templates.xml',
        'views/portal_templates.xml',
        'report/loyalty_report_templates.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'customer_loyalty/static/src/css/loyalty_owl.css',
            'customer_loyalty/static/src/js/loyalty_widget.js',
        ],
        'web.assets_frontend': [
            'customer_loyalty/static/src/js/ecommerce_points.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'LGPL-3',
}
