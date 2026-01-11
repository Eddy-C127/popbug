from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    is_payment = fields.Boolean(
        "Website Payment",
        config_parameter='ecommerce_advance_payment.is_payment'
    )
    is_full_payment = fields.Boolean(
        "Full Payment Option",
        config_parameter='ecommerce_advance_payment.is_full_payment'
    )
    prepayment_percent = fields.Float(
        "Prepayment Percentage",
        readonly=False, 
        default=50.0,
        config_parameter='ecommerce_advance_payment.prepayment_percent'
    )
    website_payment_term_id = fields.Many2one(
        'account.payment.term',
        string="eCommerce Payment Term",
        config_parameter='ecommerce_advance_payment.payment_term_id',
        help="Select the default payment term for website sales orders."
    )

    @api.constrains('prepayment_percent')
    def _check_prepayment_percent(self):
        for record in self:
            if record.prepayment_percent <= 0 or record.prepayment_percent > 100:
                raise ValidationError("Prepayment percentage must be between 1 and 100.")

    # Los métodos get_values y set_values no son necesarios 
    # cuando se usa config_parameter en los campos