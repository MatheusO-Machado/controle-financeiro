-- Q01: Transacoes acima de R$ 300
SELECT id_transacao, descricao, valor, data_transacao
FROM transacao
WHERE valor > 300
ORDER BY valor DESC;

-- Q02: Transacoes de novembro/2026
SELECT id_transacao, descricao, valor, data_transacao
FROM transacao
WHERE data_transacao BETWEEN '2026-11-01' AND '2026-11-30'
ORDER BY data_transacao;

-- Q03: Contas ativas
SELECT id_conta, nome, tipo, saldo_inicial
FROM conta
WHERE ativa = TRUE
ORDER BY nome;

-- Q04: Categorias de despesa
SELECT id_categoria, nome
FROM categoria
WHERE tipo = 'DESPESA'
ORDER BY nome;

-- Q05: Ultimas 10 transacoes
SELECT id_transacao, descricao, valor, data_transacao
FROM transacao
ORDER BY data_transacao DESC, id_transacao DESC
LIMIT 10;

-- Q06: JOIN - extrato completo (usuario, conta, categoria)
SELECT t.data_transacao, u.nome AS usuario, c.nome AS conta,
       cat.nome AS categoria, cat.tipo, t.descricao, t.valor
FROM transacao t
JOIN conta c ON c.id_conta = t.id_conta
JOIN usuario u ON u.id_usuario = c.id_usuario
JOIN categoria cat ON cat.id_categoria = t.id_categoria
ORDER BY t.data_transacao, u.nome;

-- Q07: JOIN - orcamentos e limites por categoria
SELECT u.nome AS usuario, o.mes_referencia, cat.nome AS categoria, i.valor_limite
FROM orcamento o
JOIN usuario u ON u.id_usuario = o.id_usuario
JOIN item_orcamento i ON i.id_orcamento = o.id_orcamento
JOIN categoria cat ON cat.id_categoria = i.id_categoria
ORDER BY u.nome, o.mes_referencia, cat.nome;

-- Q08: JOIN - receitas recebidas por usuario
SELECT u.nome AS usuario, c.nome AS conta, cat.nome AS categoria,
       t.valor, t.data_transacao
FROM transacao t
JOIN conta c ON c.id_conta = t.id_conta
JOIN usuario u ON u.id_usuario = c.id_usuario
JOIN categoria cat ON cat.id_categoria = t.id_categoria
WHERE cat.tipo = 'RECEITA'
ORDER BY u.nome, t.data_transacao;

-- Q09: JOIN - despesas da Ana em novembro/2026
SELECT t.data_transacao, cat.nome AS categoria, t.descricao, t.valor
FROM transacao t
JOIN conta c ON c.id_conta = t.id_conta
JOIN usuario u ON u.id_usuario = c.id_usuario
JOIN categoria cat ON cat.id_categoria = t.id_categoria
WHERE u.email = 'ana.souza@email.com'
  AND cat.tipo = 'DESPESA'
  AND t.data_transacao >= '2026-11-01'
  AND t.data_transacao < '2026-12-01'
ORDER BY t.data_transacao;

-- Q10: JOIN - saldo atual por conta (view, que usa LEFT JOIN)
SELECT u.nome AS usuario, s.nome AS conta, s.tipo, s.saldo_atual
FROM vw_saldo_conta s
JOIN usuario u ON u.id_usuario = s.id_usuario
ORDER BY u.nome, s.nome;

-- Q11: GROUP BY - total gasto por categoria
SELECT cat.nome AS categoria, COUNT(*) AS qtd, SUM(t.valor) AS total_gasto
FROM transacao t
JOIN categoria cat ON cat.id_categoria = t.id_categoria
WHERE cat.tipo = 'DESPESA'
GROUP BY cat.nome
ORDER BY total_gasto DESC;

-- Q12: GROUP BY - receitas e despesas por mes
SELECT TO_CHAR(t.data_transacao, 'YYYY-MM') AS mes, cat.tipo, SUM(t.valor) AS total
FROM transacao t
JOIN categoria cat ON cat.id_categoria = t.id_categoria
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q13: Agregacao - media e quantidade de despesas (esperado: 20 e 461,69)
SELECT COUNT(*) AS qtd_despesas, ROUND(AVG(t.valor), 2) AS media_despesa
FROM transacao t
JOIN categoria cat ON cat.id_categoria = t.id_categoria
WHERE cat.tipo = 'DESPESA';

-- Q14: Agregacao - maior, menor e soma das despesas (esperado: 1400,00; 32,00; 9233,80)
SELECT MAX(t.valor) AS maior, MIN(t.valor) AS menor, SUM(t.valor) AS total
FROM transacao t
JOIN categoria cat ON cat.id_categoria = t.id_categoria
WHERE cat.tipo = 'DESPESA';

-- Q15: Subconsulta - despesas acima da media (esperado: 8 linhas)
SELECT t.descricao, t.valor, t.data_transacao
FROM transacao t
JOIN categoria cat ON cat.id_categoria = t.id_categoria
WHERE cat.tipo = 'DESPESA'
  AND t.valor > (
      SELECT AVG(t2.valor)
      FROM transacao t2
      JOIN categoria c2 ON c2.id_categoria = t2.id_categoria
      WHERE c2.tipo = 'DESPESA'
  )
ORDER BY t.valor DESC;

-- Q16: Subconsulta - categorias sem nenhuma transacao (esperado: Assinaturas)
SELECT cat.nome, cat.tipo
FROM categoria cat
WHERE NOT EXISTS (
    SELECT 1
    FROM transacao t
    WHERE t.id_categoria = cat.id_categoria
);

-- Q17: HAVING - categorias que estouraram o orcamento (esperado: 5 linhas)
SELECT u.nome AS usuario,
       TO_CHAR(o.mes_referencia, 'YYYY-MM') AS mes,
       cat.nome AS categoria,
       i.valor_limite,
       SUM(t.valor) AS gasto
FROM orcamento o
JOIN usuario u ON u.id_usuario = o.id_usuario
JOIN item_orcamento i ON i.id_orcamento = o.id_orcamento
JOIN categoria cat ON cat.id_categoria = i.id_categoria
JOIN conta c ON c.id_usuario = o.id_usuario
JOIN transacao t ON t.id_conta = c.id_conta
                AND t.id_categoria = i.id_categoria
                AND t.data_transacao >= o.mes_referencia
                AND t.data_transacao < o.mes_referencia + INTERVAL '1 month'
GROUP BY u.nome, o.mes_referencia, cat.nome, i.valor_limite
HAVING SUM(t.valor) > i.valor_limite
ORDER BY u.nome, o.mes_referencia, cat.nome;