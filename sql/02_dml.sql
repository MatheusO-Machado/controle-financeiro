-- ============================================================================
-- INSERT: dados ficticios (executar em banco recem-criado; IDs a partir de 1)
-- ============================================================================

INSERT INTO usuario (nome, email) VALUES
    ('Ana Souza', 'ana.souza@email.com'),
    ('Bruno Lima', 'bruno.lima@email.com');

INSERT INTO conta (id_usuario, nome, tipo, saldo_inicial) VALUES
    (1, 'Carteira', 'CARTEIRA', 200.00),
    (1, 'Banco Principal', 'CORRENTE', 1500.00),
    (1, 'Reserva', 'POUPANCA', 5000.00),
    (2, 'Carteira', 'CARTEIRA', 100.00),
    (2, 'Conta Corrente', 'CORRENTE', 800.00);

INSERT INTO categoria (nome, tipo) VALUES
    ('Salário', 'RECEITA'),
    ('Freelance', 'RECEITA'),
    ('Rendimentos', 'RECEITA'),
    ('Alimentação', 'DESPESA'),
    ('Transporte', 'DESPESA'),
    ('Moradia', 'DESPESA'),
    ('Lazer', 'DESPESA'),
    ('Saúde', 'DESPESA'),
    ('Educação', 'DESPESA'),
    ('Assinaturas', 'DESPESA');

INSERT INTO transacao (id_conta, id_categoria, descricao, valor, data_transacao) VALUES
    (2, 1, 'Salário outubro', 4500.00, '2026-10-05'),
    (2, 6, 'Aluguel', 1400.00, '2026-10-06'),
    (1, 4, 'Feira da semana', 180.50, '2026-10-08'),
    (2, 5, 'Combustível', 220.00, '2026-10-10'),
    (2, 7, 'Cinema e jantar', 150.00, '2026-10-15'),
    (2, 8, 'Consulta médica', 250.00, '2026-10-18'),
    (2, 4, 'Supermercado', 620.40, '2026-10-20'),
    (3, 3, 'Rendimento poupança', 45.30, '2026-10-30'),
    (2, 1, 'Salário novembro', 4500.00, '2026-11-05'),
    (2, 6, 'Aluguel', 1400.00, '2026-11-06'),
    (2, 4, 'Supermercado', 710.00, '2026-11-12'),
    (1, 4, 'Lanche', 32.00, '2026-11-14'),
    (2, 5, 'Combustível', 240.00, '2026-11-15'),
    (2, 9, 'Curso de SQL', 350.00, '2026-11-18'),
    (2, 2, 'Projeto freelance', 900.00, '2026-11-20'),
    (2, 7, 'Show', 280.00, '2026-11-22'),
    (5, 1, 'Salário outubro', 3200.00, '2026-10-05'),
    (5, 6, 'Aluguel', 1000.00, '2026-10-07'),
    (5, 4, 'Supermercado', 480.00, '2026-10-12'),
    (4, 5, 'Transporte público', 90.00, '2026-10-14'),
    (5, 7, 'Streaming e jogos', 75.90, '2026-10-25'),
    (5, 1, 'Salário novembro', 3200.00, '2026-11-05'),
    (5, 6, 'Aluguel', 1000.00, '2026-11-07'),
    (5, 4, 'Supermercado', 530.00, '2026-11-13'),
    (4, 5, 'Transporte público', 95.00, '2026-11-16'),
    (5, 8, 'Farmácia', 130.00, '2026-11-19');

INSERT INTO orcamento (id_usuario, mes_referencia) VALUES
    (1, '2026-10-01'),
    (1, '2026-11-01'),
    (2, '2026-11-01');

INSERT INTO item_orcamento (id_orcamento, id_categoria, valor_limite) VALUES
    (1, 4, 700), (1, 5, 250), (1, 6, 1400), (1, 7, 200),
    (2, 4, 700), (2, 5, 250), (2, 6, 1400), (2, 7, 250), (2, 9, 300),
    (3, 4, 500), (3, 5, 100), (3, 6, 1000);

-- ============================================================================
-- INSERT / UPDATE / DELETE de demonstracao (deixam os dados como estavam)
-- ============================================================================

INSERT INTO transacao (id_conta, id_categoria, descricao, valor, data_transacao)
VALUES (1, 7, 'Sorvete', 12.00, '2026-11-25');

UPDATE transacao
SET valor = 15.00, descricao = 'Sorvete e picolé'
WHERE descricao = 'Sorvete';

DELETE FROM transacao
WHERE descricao = 'Sorvete e picolé';

INSERT INTO conta (id_usuario, nome, tipo)
VALUES (2, 'Conta Teste', 'CORRENTE');

UPDATE conta
SET ativa = FALSE
WHERE id_usuario = 2 AND nome = 'Conta Teste';

DELETE FROM conta
WHERE id_usuario = 2 AND nome = 'Conta Teste';

INSERT INTO orcamento (id_usuario, mes_referencia)
VALUES (2, '2026-12-01');

INSERT INTO item_orcamento (id_orcamento, id_categoria, valor_limite)
SELECT id_orcamento, 4, 400
FROM orcamento
WHERE id_usuario = 2 AND mes_referencia = '2026-12-01';

UPDATE item_orcamento
SET valor_limite = 450
WHERE id_categoria = 4
  AND id_orcamento = (
      SELECT id_orcamento
      FROM orcamento
      WHERE id_usuario = 2 AND mes_referencia = '2026-12-01'
  );

DELETE FROM orcamento
WHERE id_usuario = 2 AND mes_referencia = '2026-12-01'; -- CASCADE remove o item

-- ============================================================================
-- Violacoes de integridade (manter comentadas; mostrar na apresentacao)
-- ============================================================================

-- INSERT INTO transacao (id_conta, id_categoria, valor) VALUES (1, 4, -10); -- CHECK valor > 0
-- INSERT INTO usuario (nome, email) VALUES ('X', 'ana.souza@email.com'); -- UNIQUE email
-- INSERT INTO item_orcamento VALUES (1, 1, 100); -- trigger: categoria RECEITA
-- DELETE FROM categoria WHERE id_categoria = 4; -- FK RESTRICT