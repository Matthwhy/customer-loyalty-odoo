odoo.define('customer_loyalty.loyalty_widget', function (require) {
    'use strict';

    $(document).ready(function() {
        console.log('Widget JavaScript carregado!');

        function setupLoyaltyWidget() {
            $('.loyalty-card-widget').each(function() {
                var $widget = $(this);
                var $pointsValue = $widget.find('.loyalty-points-value');
                var $refreshTime = $widget.find('.refresh-time');

                function updateTimestamp() {
                    var now = new Date();
                    var timeStr = now.toLocaleTimeString('pt-BR');
                    $refreshTime.text(' | Atualizado às ' + timeStr);

                    $pointsValue.addClass('pulse-effect');
                    setTimeout(function() {
                        $pointsValue.removeClass('pulse-effect');
                    }, 1000);

                    console.log('Widget atualizado em tempo real!');
                }

                if (!$('#loyalty-pulse-css').length) {
                    $('head').append(`
                        <style id="loyalty-pulse-css">
                            .pulse-effect {
                                animation: pulse 0.5s ease-in-out;
                            }
                            @keyframes pulse {
                                0% { transform: scale(1); }
                                50% { transform: scale(1.05); }
                                100% { transform: scale(1); }
                            }
                            .loyalty-level-item.active {
                                animation: glow 2s ease-in-out infinite alternate;
                            }
                            @keyframes glow {
                                from { box-shadow: 0 0 5px rgba(0, 123, 255, 0.3); }
                                to { box-shadow: 0 0 15px rgba(0, 123, 255, 0.6); }
                            }
                        </style>
                    `);
                }

                updateTimestamp();

                setInterval(updateTimestamp, 30000);

                console.log('Widget configurado com JavaScript em tempo real!');
            });
        }

        setupLoyaltyWidget();

        $(document).on('DOMNodeInserted', function() {
            setTimeout(setupLoyaltyWidget, 100);
        });
    });
});
