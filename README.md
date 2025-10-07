Roteiro lógico de modelagem (Olist)
Entidades brutas principais
olist_customers_dataset: clientes
olist_orders_dataset: pedidos (status, timestamps)
olist_order_items_dataset: itens do pedido (preço, frete, seller_id)
olist_order_payments_dataset: pagamentos (parcelas, método, valor)
olist_order_reviews_dataset: reviews (score, timestamps)
olist_products_dataset: produtos (categoria, dimensões)
olist_sellers_dataset: sellers
olist_geolocation_dataset: CEP/lat/long (ajuda em d_geo)
Definições de grain
f_orders: 1 linha por order_id
f_order_items: 1 linha por (order_id, order_item_id)
f_payments: 1 linha por (order_id, payment_sequential)
Dimensões
d_customer: 1 por customer_unique_id (chave natural para coortes e LTV); mantenha customer_id para vínculo com orders
d_seller: 1 por seller_id
d_product: 1 por product_id (com categoria normalizada)
d_date: calendário (dia, semana ISO, mês, trimestre, feriado opcional)
d_geo: mapeamento por CEP prefixo/bairro/cidade/UF (use customer_state/seller_state como mínimo viável)
Fatos e colunas derivadas úteis
f_orders:
order_id, customer_id, order_status
timestamps: purchase, approved, carrier, delivered, estimated_delivery
SLA_entrega_dias = delivered - carrier
atraso_vs_estimativa = delivered - estimated_delivery
f_order_items:
preço_item, frete_item, seller_id, product_id
receita_item = preço_item
margem_bruta_aprox = preço_item - frete_item (proxy simples)
f_payments:
método, parcelas, valor
f_reviews:
review_score, review_creation_date, review_answer_timestamp
NPS_proxy = case when score>=9 then 1 when score<=6 then -1 else 0 end
Chaves e integridade
orders ↔ customers via customer_id
order_items ↔ orders via order_id
order_items ↔ sellers/products via seller_id/product_id
payments/reviews ↔ orders via order_id
Checks rápidos
Totais: sum(payments) ≈ sum(order_items.price+freight) por order_id (diferenças existem)
Duplicidade: (order_id, order_item_id) único
Timestamps: delivered >= purchase; aproxime outliers
15 perguntas de negócio para resolver com SQL
Nível 1 — Fundamentos

Receita e pedidos por mês, com taxa de crescimento m/m.
Ticket médio por mês e por categoria de produto.
Fill rate: % de pedidos delivered vs. shipped vs. canceled por mês.
Distribuição de review_score por categoria e por seller.
Nível 2 — Diagnóstico
5) Atraso médio de entrega vs. review_score: qual o coeficiente de correlação por categoria?
6) Quais 10 sellers com maior cancel_rate ajustado pelo mix de categorias?
7) Quais categorias têm maior frete médio por kg/volume (use dimensões físicas do produto como proxy)?
8) Pagamentos: ticket médio por método (boleto, cartão) e impacto em cancelamentos.

Nível 3 — Comportamento e coortes
9) Coorte por mês de primeira compra (customer_unique_id): retenção D30/D60/D90 e LTV cumulativo por coorte.
10) Recompra: tempo médio entre pedidos por cliente e por categoria âncora (primeira compra).
11) RFM em SQL: classifique clientes em quantis e cruze com review_score médio.

Nível 4 — Operação e marketplace
12) SLA de entrega por seller e UF de destino; identifique outliers de SLA (p90 acima do dobro da mediana).
13) Painel de saúde do catálogo: categorias com maior % de itens sem review e alta devolução/cancelamento.
14) Cross-sell: pares de categorias compradas no mesmo cliente em janela de 30 dias, ordenadas por lift.
15) “Campanha” proxy: compare semanas com pico de pedidos vs. 4 semanas anteriores para detecção de gargalos (SLA, cancelamento, reviews).