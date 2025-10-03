import logging
from odoo import models, fields, api, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class ResPartner(models.Model):
    _inherit = 'res.partner'

    loyalty_level = fields.Selection([
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold')
    ], default='bronze', compute='_compute_loyalty_level', store=True, search='_search_loyalty_level')

    def _search_loyalty_level(self, operator, value):
        wallet_ids = self.env['customer.loyalty.wallet'].search([
            ('level', operator, value)
        ]).partner_id.ids
        return [('id', 'in', wallet_ids)]

    loyalty_wallet_id = fields.Many2one(
        'customer.loyalty.wallet',
        string='Carteira de Pontos',
        compute='_compute_loyalty_wallet'
    )

    loyalty_points = fields.Integer(
        string='Pontos de Fidelidade',
        compute='_compute_loyalty_points',
        help='Total de pontos acumulados'
    )

    @api.depends('loyalty_wallet_id.points')
    def _compute_loyalty_points(self):
        """Calcula pontos totais da carteira"""
        for partner in self:
            if partner.loyalty_wallet_id:
                partner.loyalty_points = partner.loyalty_wallet_id.points
            else:
                partner.loyalty_points = 0

    @api.depends('loyalty_points')
    def _compute_loyalty_level(self):
        """Calcula o nível de fidelidade baseado nos pontos"""
        for partner in self:
            if partner.loyalty_points >= 5000:
                partner.loyalty_level = 'gold'
            elif partner.loyalty_points >= 1000:
                partner.loyalty_level = 'silver'
            else:
                partner.loyalty_level = 'bronze'

    def _compute_loyalty_wallet(self):
        """Obtém a carteira de pontos do cliente"""
        for partner in self:
            wallet = self.env['customer.loyalty.wallet'].search([
                ('partner_id', '=', partner.id)
            ], limit=1)
            partner.loyalty_wallet_id = wallet

    def upgrade_level(self):
        """Atualiza o nível do cliente baseado nos pontos"""
        for partner in self:
            if partner.loyalty_wallet_id:
                # Força recálculo dos campos computados
                partner._compute_loyalty_points()
                partner._compute_loyalty_level()

                # Log da mudança de nível se necessário
                if partner.loyalty_wallet_id and partner.loyalty_level != partner.loyalty_wallet_id.level:
                    # Aqui poderia adicionar lógica para notificar mudança de nível
                    pass

    def get_loyalty_benefits(self):
        """Retorna benefícios baseados no nível atual"""
        benefits = {
            'bronze': {
                'name': 'Bronze',
                'discount': 0,
                'description': 'Cliente Bronze - Acumule mais pontos para desbloquear benefícios!'
            },
            'silver': {
                'name': 'Silver',
                'discount': 5,
                'description': 'Cliente Silver - 5% de desconto em compras acima de R$ 100,00'
            },
            'gold': {
                'name': 'Gold',
                'discount': 10,
                'description': 'Cliente Gold - 10% de desconto em todas as compras + frete grátis'
            }
        }
        return benefits.get(self.loyalty_level, benefits['bronze'])

    def can_redeem_points(self, points_needed):
        """Verifica se o cliente pode resgatar a quantidade de pontos"""
        return self.loyalty_points >= points_needed

    def redeem_points(self, points, description=None):
        """Resgata pontos da carteira do cliente"""
        if not self.loyalty_wallet_id:
            raise UserError(_('Cliente não possui carteira de pontos!'))

        return self.loyalty_wallet_id.remove_points(
            points=points,
            description=description or _('Pontos resgatados')
        )

    @api.model
    def send_gold_loyalty_email(self):
        """Método chamado pelo cron job para enviar emails para clientes Gold"""
        # Busca todos os clientes Gold com email
        gold_customers = self.search([
            ('loyalty_level', '=', 'gold'),
            ('email', '!=', False),
            ('is_company', '=', False)
        ])

        template = self.env.ref('customer_loyalty.email_template_loyalty_gold')

        for customer in gold_customers:
            try:
                template.send_mail(customer.id, force_send=True)
                _logger.info(f'Email de fidelidade enviado para cliente Gold: {customer.name} ({customer.email})')
            except Exception as e:
                _logger.error(f'Erro ao enviar email para {customer.name}: {str(e)}')

        return True

