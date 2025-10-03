from odoo import models, fields, api, _
import math

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    loyalty_points_earned = fields.Integer(
        compute='_compute_loyalty_points_earned',
        store=True
    )

    @api.depends('amount_total')
    def _compute_loyalty_points_earned(self):
        """Calcula pontos baseado no valor total: 1 ponto a cada R$ 10,00"""
        for order in self:
            if order.amount_total > 0:
                # 1 ponto a cada R$ 10,00 (valor em centavos)
                order.loyalty_points_earned = math.floor(order.amount_total / 10)
            else:
                order.loyalty_points_earned = 0

    def action_confirm(self):
        """Override para adicionar pontos ao confirmar o pedido"""
        result = super().action_confirm()

        for order in self:
            if order.partner_id and order.loyalty_points_earned > 0:
                # Obtém ou cria carteira do cliente
                wallet = self.env['customer.loyalty.wallet'].get_or_create_wallet(order.partner_id.id)

                # Adiciona pontos
                wallet.add_points(
                    points=order.loyalty_points_earned,
                    sale_order_id=order.id,
                    description=_('Pontos ganhos com pedido %s') % order.name
                )

        return result

    def action_cancel(self):
        """Override para remover pontos ao cancelar o pedido"""
        result = super().action_cancel()

        for order in self:
            if order.partner_id and order.loyalty_points_earned > 0:
                # Busca carteira do cliente
                wallet = self.env['customer.loyalty.wallet'].search([
                    ('partner_id', '=', order.partner_id.id)
                ], limit=1)

                if wallet:
                    # Remove pontos
                    wallet.remove_points(
                        points=order.loyalty_points_earned,
                        description=_('Pontos removidos - pedido cancelado %s') % order.name
                    )

        return result
