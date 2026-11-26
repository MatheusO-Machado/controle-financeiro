DROP TABLE IF EXISTS item_orcamento, orcamento, transacao, categoria, conta, usuario CASCADE;
DROP FUNCTION IF EXISTS fn_item_orcamento_despesa() CASCADE;

CREATE TABLE usuario (
    id_usuario INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    data_cadastro DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE conta (
    id_conta INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuario (id_usuario) ON DELETE RESTRICT,
    nome VARCHAR(60) NOT NULL,
    tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('CARTEIRA', 'CORRENTE', 'POUPANCA')),
    saldo_inicial NUMERIC(12,2) NOT NULL DEFAULT 0,
    ativa BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (id_usuario, nome)
);

CREATE TABLE categoria (
    id_categoria INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(60) NOT NULL,
    tipo VARCHAR(7) NOT NULL CHECK (tipo IN ('RECEITA', 'DESPESA')),
    UNIQUE (nome, tipo)
);

CREATE TABLE transacao (
    id_transacao INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_conta INT NOT NULL REFERENCES conta (id_conta) ON DELETE RESTRICT,
    id_categoria INT NOT NULL REFERENCES categoria (id_categoria) ON DELETE RESTRICT,
    descricao VARCHAR(150),
    valor NUMERIC(12,2) NOT NULL CHECK (valor > 0),
    data_transacao DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE INDEX idx_transacao_data ON transacao (data_transacao);
CREATE INDEX idx_transacao_conta ON transacao (id_conta);

CREATE TABLE orcamento (
    id_orcamento INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuario (id_usuario) ON DELETE CASCADE,
    mes_referencia DATE NOT NULL CHECK (EXTRACT(DAY FROM mes_referencia) = 1),
    UNIQUE (id_usuario, mes_referencia)
);

CREATE TABLE item_orcamento (
    id_orcamento INT NOT NULL REFERENCES orcamento (id_orcamento) ON DELETE CASCADE,
    id_categoria INT NOT NULL REFERENCES categoria (id_categoria) ON DELETE RESTRICT,
    valor_limite NUMERIC(12,2) NOT NULL CHECK (valor_limite > 0),
    PRIMARY KEY (id_orcamento, id_categoria)
);

CREATE FUNCTION fn_item_orcamento_despesa() RETURNS TRIGGER AS $$
BEGIN
    IF (SELECT tipo FROM categoria WHERE id_categoria = NEW.id_categoria) <> 'DESPESA' THEN
        RAISE EXCEPTION 'Orçamento só aceita categorias de DESPESA';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_item_orcamento_despesa
BEFORE INSERT OR UPDATE ON item_orcamento
FOR EACH ROW EXECUTE FUNCTION fn_item_orcamento_despesa();

CREATE VIEW vw_saldo_conta AS
SELECT c.id_conta, c.id_usuario, c.nome, c.tipo, c.ativa,
       c.saldo_inicial + COALESCE(SUM(CASE WHEN cat.tipo = 'RECEITA' THEN t.valor ELSE -t.valor END), 0) AS saldo_atual
FROM conta c
LEFT JOIN transacao t ON t.id_conta = c.id_conta
LEFT JOIN categoria cat ON cat.id_categoria = t.id_categoria
GROUP BY c.id_conta;