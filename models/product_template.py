from odoo import models, fields, api, _
from odoo.exceptions import UserError

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    loyalty_points_cost = fields.Integer(
        string='Custo em Pontos',
        help='Quantidade de pontos necessários para trocar este produto',
        default=0
    )
    allow_points_purchase = fields.Boolean(
        string='Permitir Compra com Pontos',
        default=False,
        help='Se marcado, este produto pode ser comprado usando pontos de fidelidade'
    )
    points_discount_percent = fields.Float(
        string='Desconto por Pontos (%)',
        default=0.0,
        help='Percentual de desconto aplicado quando comprado com pontos'
    )
    min_points_for_discount = fields.Integer(
        string='Pontos Mínimos para Desconto',
        default=0,
        help='Pontos mínimos necessários para aplicar desconto'
    )

    @api.constrains('loyalty_points_cost', 'allow_points_purchase')
    def _check_points_configuration(self):
        for product in self:
            if product.allow_points_purchase and product.loyalty_points_cost <= 0:
                raise UserError(_('Produtos que permitem compra com pontos devem ter um custo em pontos maior que zero!'))

    def get_points_price(self, partner_id=None):
        """Retorna o preço em pontos para um produto"""
        if not self.allow_points_purchase:
            return 0

        if partner_id:
            partner = self.env['res.partner'].browse(partner_id)
            if partner.loyalty_points >= self.min_points_for_discount and self.points_discount_percent > 0:
                discount_factor = 1 - (self.points_discount_percent / 100)
                return int(self.loyalty_points_cost * discount_factor)

        return self.loyalty_points_cost

    def can_purchase_with_points(self, partner_id=None):
        """Verifica se o produto pode ser comprado com pontos"""
        if not self.allow_points_purchase:
            return False

        if partner_id:
            partner = self.env['res.partner'].browse(partner_id)
            required_points = self.get_points_price(partner_id)
            return partner.loyalty_points >= required_points

        return True
