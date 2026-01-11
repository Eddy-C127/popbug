# -*- encoding: utf-8 -*-
from odoo import http
from odoo.http import request


class WebsiteSaleFullPayment(http.Controller):
    @http.route(['/shop/full_payment'], type='http', auth="public", website=True)
    def full_payment(self, **post):
        order = request.website.sale_get_order()
        if order:
            # Cambiar a pago completo y recalcular
            order.sudo().is_half_payment = False
            order.sudo()._compute_due_amount()
            order.sudo()._update_amount_total()
        return request.redirect('/shop/cart')

    @http.route(['/shop/reset_advance_payment'], type='http', auth="public", website=True)
    def reset_advance_payment(self, **post):
        order = request.website.sale_get_order()
        if order:
            order.sudo().reset_advance_payment()
        return request.redirect('/shop/cart')


class WebsiteSalePayment(http.Controller):
    
    @http.route(['/shop/payment/transaction/<int:order_id>'], type='json', auth="public", website=True)
    def payment_transaction(self, order_id, **kwargs):
        """Intercept payment transaction creation to adjust amount for advance payments"""
        order = request.env['sale.order'].sudo().browse(order_id)
        
        if order.exists():
            # Ensure amounts are calculated correctly
            order._compute_due_amount()
            order._update_amount_total()
            
            # Update any draft payment transactions for this order
            draft_transactions = request.env['payment.transaction'].sudo().search([
                ('sale_order_ids', 'in', [order.id]),
                ('state', '=', 'draft')
            ])
            
            if draft_transactions:
                config = request.env['ir.config_parameter'].sudo()
                is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
                
                if is_payment_enabled and order.is_half_payment and order.paid_amount > 0:
                    for transaction in draft_transactions:
                        transaction.write({'amount': order.paid_amount})
        
        return {'status': 'success'}

