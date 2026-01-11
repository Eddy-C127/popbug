# -*- encoding: utf-8 -*-

from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    new_total = fields.Float(string="Total Amount", compute='_compute_due_amount', store=True)
    due_amount = fields.Float(string="Due Amount", compute='_compute_due_amount', store=True)
    paid_amount = fields.Float(string="Paid Amount", compute='_compute_due_amount', store=True)
    is_half_payment = fields.Boolean(string="Half Payment", default=True)

    @api.depends('is_half_payment', 'order_line', 'order_line.price_total')
    def _compute_due_amount(self):
        for order in self:
            config = self.env['ir.config_parameter'].sudo()
            is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
            prepayment_percent = float(config.get_param('ecommerce_advance_payment.prepayment_percent', default='50.0'))
            payment_term_id = config.get_param('ecommerce_advance_payment.payment_term_id', default=False)
            
            # Calcular el total real basado en las líneas de pedido
            order.new_total = sum(line.price_total for line in order.order_line)
            
            if is_payment_enabled and payment_term_id and order.is_half_payment:
                # Calcular el monto a pagar basado en el porcentaje
                order.paid_amount = order.new_total * (prepayment_percent / 100.0)
                order.due_amount = order.new_total - order.paid_amount
                order.payment_term_id = int(payment_term_id) if payment_term_id else False
            else:
                # Pago completo
                order.paid_amount = order.new_total
                order.due_amount = 0.0
                order.payment_term_id = False

    @api.onchange('order_line')
    def _onchange_order_line(self):
        """Automatically update due amount when cart quantity changes"""
        self._compute_due_amount()
        self._update_amount_total()
        
    @api.onchange('is_half_payment')
    def _onchange_is_half_payment(self):
        """Update amounts when payment mode changes"""
        self._compute_due_amount()
        self._update_amount_total()

    def _update_amount_total(self):
        """Update amount_total based on payment mode"""
        for order in self:
            config = self.env['ir.config_parameter'].sudo()
            is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
            
            if is_payment_enabled and order.is_half_payment and order.paid_amount > 0:
                order.amount_total = order.paid_amount
            else:
                order.amount_total = order.new_total
                
    @api.model
    def create(self, vals):
        """Override create to set initial amount_total correctly"""
        order = super().create(vals)
        order._compute_due_amount()
        order._update_amount_total()
        return order
        
    def write(self, vals):
        """Override write to maintain amount_total consistency"""
        result = super().write(vals)
        
        # Update amounts if relevant fields changed
        if any(field in vals for field in ['order_line', 'is_half_payment']):
            self._compute_due_amount()
            self._update_amount_total()
        
        return result

    def reset_advance_payment(self):
        """Resets the order back to advance payment mode"""
        for order in self:
            order.is_half_payment = True
            # Forzar recálculo de los montos
            order._compute_due_amount()
            order._update_amount_total()
            
    def _get_payment_amount(self):
        """Get the amount that should be charged for payment"""
        self.ensure_one()
        config = self.env['ir.config_parameter'].sudo()
        is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
        
        if is_payment_enabled and self.is_half_payment:
            self._compute_due_amount()
            return self.paid_amount if self.paid_amount > 0 else self.amount_total
        
        return self.amount_total

    def action_confirm(self):
        """Override to handle advance payment confirmation"""
        result = super().action_confirm()
        
        # For advance payment orders, ensure proper status
        config = self.env['ir.config_parameter'].sudo()
        is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
        
        if is_payment_enabled:
            for order in self:
                if order.is_half_payment and order.due_amount > 0:
                    # Add a note about the advance payment
                    order.message_post(
                        body=f"Advance payment confirmed. Paid: {order.paid_amount:.2f}, Pending: {order.due_amount:.2f}"
                    )
        
        return result

    def _prepare_invoice(self):
        """Override to handle advance payment invoicing"""
        invoice_vals = super()._prepare_invoice()
        
        config = self.env['ir.config_parameter'].sudo()
        is_payment_enabled = config.get_param('ecommerce_advance_payment.is_payment', default='False') == 'True'
        
        if is_payment_enabled and self.is_half_payment:
            # For advance payments, we might want to create the full invoice
            # but mark it as partially paid
            pass  # Keep the full invoice amount for proper accounting
        
        return invoice_vals

    
  