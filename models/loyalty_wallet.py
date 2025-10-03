from odoo import models, fields, api, _
from odoo.exceptions import UserError
from functools import wraps

class CustomerLoyaltyWallet(models.Model):
    _name = 'customer.loyalty.wallet'
    _rec_name = 'partner_id'
    _order = 'points desc'

    partner_id = fields.Many2one(
        'res.partner',
        required=True,
        ondelete='cascade',
        domain=[('is_company', '=', False)]
    )
    points = fields.Integer(
        default=0,
        readonly=True
    )
    history_ids = fields.One2many(
        'customer.loyalty.history',
        'wallet_id',
        string='Histórico de Pontos'
    )
    level = fields.Selection([
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold')
    ], string='Nível Atual', compute='_compute_level', store=True)

    can_edit_points = fields.Boolean(
        compute='_compute_can_edit_points',
        help='Se o usuário atual pode editar pontos manualmente'
    )

    _sql_constraints = [
        ('unique_partner', 'UNIQUE(partner_id)',
         'Cada cliente pode ter apenas uma carteira de pontos!')
    ]

    def write(self, vals):
        """Atualiza nível do partner quando pontos mudam"""
        if 'points' in vals:
            self.partner_id.upgrade_level()
        return super().write(vals)

    @api.depends('points')
    def _compute_level(self):
        """Calcula o nível do cliente baseado nos pontos"""
        for wallet in self:
            if wallet.points >= 5000:
                wallet.level = 'gold'
            elif wallet.points >= 1000:
                wallet.level = 'silver'
            else:
                wallet.level = 'bronze'

    def add_points(self, points, sale_order_id=None, description=None):
        """Adiciona pontos à carteira do cliente"""
        if points <= 0:
            raise UserError(_('Os pontos devem ser maiores que zero!'))

        # Cria histórico PRIMEIRO (antes de mudar pontos)
        self.env['customer.loyalty.history'].create({
            'wallet_id': self.id,
            'sale_order_id': sale_order_id,
            'points': points,
            'description': description or _('Pontos adicionados'),
        })

        # Atualiza pontos
        self.points += points

        # Atualiza nível do partner
        self.partner_id.upgrade_level()

        return self.env['customer.loyalty.wallet'].browse(self.id)

    @api.model
    def deduct_points_ecommerce(self, partner_id, points_to_deduct, product_name):
        """Método específico para dedução de pontos via e-commerce"""
        wallet = self.search([('partner_id', '=', partner_id)], limit=1)
        if not wallet:
            raise UserError(_('Wallet não encontrado para o parceiro'))

        if wallet.points < points_to_deduct:
            raise UserError(_('Pontos insuficientes'))

        wallet.remove_points(
            points_to_deduct,
            description=_('Compra de produto: %s') % product_name
        )

        return {'success': True, 'new_points': wallet.points}

    @api.model
    def update_points_direct(self, wallet_id, new_points):
        """Método público para atualizar pontos diretamente (sem permissões)"""
        try:
            wallet = self.browse(wallet_id)
            if wallet.exists():
                wallet.write({'points': new_points})
                return True
            return False
        except Exception as e:
            return False

    @api.model
    def deduct_points_with_history(self, wallet_id, points_to_deduct, product_name):
        """Método que deduz pontos e cria entrada no histórico"""
        try:
            wallet = self.browse(wallet_id)
            if not wallet.exists():
                return {'success': False, 'message': 'Wallet não encontrado'}

            if wallet.points < points_to_deduct:
                return {'success': False, 'message': 'Pontos insuficientes'}

            # Usar o método remove_points que já cria o histórico
            wallet.remove_points(
                points_to_deduct,
                description=_('Compra de produto: %s') % product_name
            )

            return {'success': True, 'new_points': wallet.points}

        except Exception as e:
            return {'success': False, 'message': str(e)}

    def remove_points(self, points, description=None):
        """Remove pontos da carteira do cliente"""
        if points <= 0:
            raise UserError(_('Os pontos devem ser maiores que zero!'))

        if self.points < points:
            raise UserError(_('Pontos insuficientes! Cliente possui apenas %d pontos.') % self.points)

        # Cria histórico PRIMEIRO
        self.env['customer.loyalty.history'].create({
            'wallet_id': self.id,
            'points': -points,
            'description': description or _('Pontos removidos'),
        })

        # Atualiza pontos
        self.write({'points': self.points - points})

        # Atualiza nível do partner
        self.partner_id.upgrade_level()

        return self.env['customer.loyalty.wallet'].browse(self.id)

    @api.model
    def get_or_create_wallet(self, partner_id):
        """Obtém ou cria uma carteira para o cliente"""
        wallet = self.search([('partner_id', '=', partner_id)], limit=1)
        if not wallet:
            wallet = self.create({'partner_id': partner_id})
        return wallet

    @api.depends()
    def _compute_can_edit_points(self):
        """Verifica se o usuário atual pode editar pontos"""
        is_card_member = self.env.user.has_group('customer_loyalty.group_loyalty_card')
        for wallet in self:
            wallet.can_edit_points = is_card_member

    def action_edit_points(self):
        """Abre wizard para edição de pontos"""
        if not self.env.user.has_group('customer_loyalty.group_loyalty_card'):
            raise UserError(_('Você não tem permissão para editar pontos!'))

        return {
            'name': _('Editar Pontos'),
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'customer.loyalty.wizard',
            'target': 'new',
            'context': {
                'default_wallet_id': self.id,
                'default_current_points': self.points,
            }
        }

class CustomerLoyaltyHistory(models.Model):
    _name = 'customer.loyalty.history'
    _description = 'Histórico de Pontos'
    _order = 'date desc'

    wallet_id = fields.Many2one(
        'customer.loyalty.wallet',
        string='Carteira',
        required=True,
        ondelete='cascade'
    )
    sale_order_id = fields.Many2one(
        'sale.order',
        string='Pedido de Venda',
        ondelete='set null'
    )
    points = fields.Integer(
        string='Pontos',
        required=True,
        help='Pontos positivos para adição, negativos para remoção'
    )
    date = fields.Datetime(
        string='Data',
        default=fields.Datetime.now,
        required=True
    )
    description = fields.Char(
        string='Descrição',
        help='Descrição da transação de pontos'
    )
    partner_id = fields.Many2one(
        related='wallet_id.partner_id',
        string='Cliente',
        store=True
    )
