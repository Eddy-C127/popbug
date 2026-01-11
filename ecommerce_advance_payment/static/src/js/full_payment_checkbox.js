
/** @odoo-module **/

import publicWidget from '@web/legacy/js/public/public_widget';

// Widget para manejar los botones de pago en el carrito
publicWidget.registry.PaymentOptionButtons = publicWidget.Widget.extend({
    selector: '.payment-button',
    events: {
        'click': '_onPaymentOptionClick',
    },

    /**
     * Maneja el click en los botones de opción de pago
     * @private
     * @param {Event} ev
     */
    _onPaymentOptionClick(ev) {
        // Mostrar indicador de carga
        const $button = $(ev.currentTarget);
        const originalText = $button.text();
        $button.prop('disabled', true).text('Processing...');
        
        // El href manejará la redirección
        setTimeout(() => {
            $button.prop('disabled', false).text(originalText);
        }, 2000);
    },
});

export default publicWidget.registry.PaymentOptionButtons;
