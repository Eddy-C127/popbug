# -*- coding: utf-8 -*-
{
    'name': "Website Sale Default Address",
    'summary': """
        Establece valores por defecto en el formulario de dirección del checkout.
    """,
    'description': """
        Este módulo autocompleta los campos requeridos en la página /shop/address
        con valores predeterminados para agilizar el proceso de compra para
        clientes nuevos o invitados.
    """,
    'author': "Tu Nombre",
    'website': "https://www.tuempresa.com",
    'category': 'Website/eCommerce',
    'version': '1.0',
    # Este módulo depende del módulo de eCommerce de Odoo.
    'depends': ['website_sale'],
    # Aquí le decimos a Odoo que cargue nuestro archivo XML.
    'data': [
        'views/templates.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
