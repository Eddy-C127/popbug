# -*- encoding: utf-8 -*-

from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    def _send_payment_request(self):
        """Override to ensure correct amount before sending payment request"""
        for transaction in self:
            if transaction.sale_order_ids:
                order = transaction.sale_order_ids[0]
                config = self.env['ir.config_parameter'].sudo()
                is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
                
                if is_payment_enabled and order.is_half_payment and order.paid_amount > 0:
                    if transaction.amount != order.paid_amount:
                        transaction.amount = order.paid_amount
                        _logger.info(f"Adjusted payment transaction {transaction.id} amount to {order.paid_amount} before sending payment request")
        
        return super()._send_payment_request()

    def _process_notification_data(self, notification_data):
        """Override to handle payment processing correctly for advance payments"""
        result = super()._process_notification_data(notification_data)
        
        # After processing, if this was an advance payment, use the handler
        for transaction in self:
            if transaction.sale_order_ids and transaction.state == 'done':
                handler = self.env['payment.advance.handler']
                handler.process_advance_payment_success(transaction.id)
        
        return result

    def _reconcile_after_done(self):
        """Override reconciliation to handle advance payments correctly"""
        # Let the normal reconciliation process handle most of the work
        result = super()._reconcile_after_done()
        
        # Add any additional logging for advance payments
        for transaction in self:
            if transaction.sale_order_ids and transaction.state == 'done':
                for order in transaction.sale_order_ids:
                    config = self.env['ir.config_parameter'].sudo()
                    is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
                    
                    if is_payment_enabled and order.is_half_payment:
                        _logger.info(f"Advance payment transaction {transaction.id} reconciled for order {order.name}")
        
        return result