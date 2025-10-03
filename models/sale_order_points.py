from odoo import models, fields, api, _
from odoo.exceptions import UserError

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    is_points_purchase = fields.Boolean(
        string='Compra com Pontos',
        default=False
    )
    points_used = fields.Integer(
        string='Pontos Utilizados',
        default=0
    )

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    total_points_used = fields.Integer(
        string='Total de Pontos Utilizados',
        compute='_compute_total_points_used',
        store=True
    )
    has_points_purchase = fields.Boolean(
        string='Contém Compra com Pontos',
        compute='_compute_has_points_purchase',
        store=True
    )

    @api.depends('order_line.points_used')
    def _compute_total_points_used(self):
        for order in self:
            order.total_points_used = sum(order.order_line.mapped('points_used'))

    @api.depends('order_line.is_points_purchase')
    def _compute_has_points_purchase(self):
        for order in self:
            order.has_points_purchase = any(order.order_line.mapped('is_points_purchase'))
