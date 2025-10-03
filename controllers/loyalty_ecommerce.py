from odoo import http, fields, _
from odoo.http import request
from odoo.addons.website_sale.controllers.main import WebsiteSale
import json

class LoyaltyEcommerceController(http.Controller):

    @http.route('/loyalty/get_product_points', type='json', auth='public', website=True)
    def get_product_points(self, product_id):
        """Retorna informações de pontos de um produto"""
        try:
            product = request.env['product.template'].browse(product_id)
            if not product.exists():
                return {'error': 'Produto não encontrado'}

            return {
                'product_id': product.id,
                'loyalty_points_cost': product.loyalty_points_cost,
                'allow_points_purchase': product.allow_points_purchase,
            }
        except Exception as e:
            return {'error': str(e)}
