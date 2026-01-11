# -*- encoding: utf-8 -*-

from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class PaymentAdvancePaymentHandler(models.TransientModel):
    _name = 'payment.advance.handler'
    _description = 'Advance Payment Handler'

    @api.model
    def process_advance_payment_success(self, transaction_id):
        """Process successful advance payment transactions"""
        transaction = self.env['payment.transaction'].browse(transaction_id)
        
        if not transaction.exists() or not transaction.sale_order_ids:
            return False
            
        order = transaction.sale_order_ids[0]
        config = self.env['ir.config_parameter'].sudo()
        is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
        
        if not is_payment_enabled or not order.is_half_payment:
            return True  # Process normally for non-advance payments
            
        try:
            # Confirm the order if it's in draft state
            if order.state in ['draft', 'sent']:
                order.sudo().action_confirm()
                
            # Create invoice if needed
            if not order.invoice_ids and order.state == 'sale':
                invoices = order.sudo()._create_invoices()
                
                # Post the invoice
                if invoices:
                    for invoice in invoices:
                        if invoice.state == 'draft':
                            invoice.sudo().action_post()
                            
            # Add payment information to the order
            order.sudo().message_post(
                body=f"""
                <p><strong>Advance Payment Processed Successfully</strong></p>
                <ul>
                    <li>Transaction ID: {transaction.reference}</li>
                    <li>Paid Amount: {transaction.amount:.2f} {order.currency_id.name}</li>
                    <li>Remaining Due: {order.due_amount:.2f} {order.currency_id.name}</li>
                    <li>Total Order: {order.new_total:.2f} {order.currency_id.name}</li>
                </ul>
                <p>Order confirmed with advance payment.</p>
                """
            )
            
            _logger.info(f"Successfully processed advance payment for order {order.name}")
            return True
            
        except Exception as e:
            _logger.error(f"Error processing advance payment for order {order.name}: {str(e)}")
            return False