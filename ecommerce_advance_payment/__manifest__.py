# -*- coding: utf-8 -*-

{
    'name': 'E-Commerce Advance payment',
    'version': '18.0.0.0.0',
    'category': 'Website',
    'summary': 'This module ensures customers can select their preferred payment method during checkout, enhancing flexibility and transparency',
    'description': 'This module ensures customers can select their preferred payment method during checkout, enhancing flexibility and transparency',
    'author': 'Kolpolok Limited',
    'website': 'https://www.kolpoloktechnologies.com/',
    'license': 'LGPL-3',
    'price': '10.00',
    'currency': 'USD',
    'images': [
        'static/description/banner.gif'
    ],
    'depends': ['base', 'sale', 'website', 'website_sale', 'payment'],
    'data': [
        'security/ir.model.access.csv',
        'views/website_template.xml',
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
    'application': True,
}
