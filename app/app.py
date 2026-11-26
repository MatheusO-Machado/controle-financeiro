from datetime import date
from decimal import Decimal

import altair as alt
import pandas as pd
import psycopg
import streamlit as st

from db import execute, query

st.set_page_config(
    page_title='FinControl — Controle Financeiro',
    page_icon='💠',
    layout='wide',
    initial_sidebar_state='expanded',
)

st.markdown(
    """
    <style>
        /* Oculta o botao Deploy na barra superior para visual limpo */
        [data-testid="stAppDeployButton"] {
            display: none;
        }

        .block-container {
            padding-top: 3.2rem;
            padding-bottom: 2.2rem;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.65rem;
            font-weight: 700;
        }

        [data-testid="stMetricLabel"] {
            font-size: 0.9rem;
            opacity: 0.85;
        }

        .subtitulo-pagina {
            color: #9ca3af;
            font-size: 0.95rem;
            margin-top: -0.6rem;
            margin-bottom: 0.4rem;
        }

        /* Marca do sistema na barra lateral */
        .brand-box {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.35rem 0.2rem 0.85rem 0.2rem;
            margin-bottom: 0.3rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.18);
        }

        .brand-logo {
            width: 40px;
            height: 40px;
            border-radius: 12px;
            background: linear-gradient(135deg, #2563eb 0%, #06b6d4 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-weight: 800;
            font-size: 1.05rem;
            letter-spacing: -0.5px;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
            flex-shrink: 0;
        }

        .brand-title {
            font-size: 1.12rem;
            font-weight: 700;
            line-height: 1.15;
            margin: 0;
        }

        .brand-sub {
            font-size: 0.76rem;
            color: #9ca3af;
            margin: 0.12rem 0 0 0;
        }

        /* Card de perfil do usuario */
        .user-card {
            display: flex;
            align-items: center;
            gap: 0.7rem;
            padding: 0.65rem 0.75rem;
            border-radius: 12px;
            background: rgba(148, 163, 184, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.18);
            margin-top: 0.6rem;
            margin-bottom: 0.5rem;
        }

        .user-avatar {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.85rem;
            flex-shrink: 0;
        }

        .user-info {
            min-width: 0;
        }

        .user-name {
            font-weight: 600;
            font-size: 0.9rem;
            margin: 0;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .user-email {
            font-size: 0.75rem;
            color: #9ca3af;
            margin: 0.05rem 0 0 0;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .nav-label {
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9ca3af;
            margin: 0.85rem 0 0.45rem 0.25rem;
        }

        /* Botoes animados do menu lateral */
        [data-testid="stSidebar"] button[kind="secondary"],
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
            justify-content: flex-start;
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 10px;
            padding: 0.55rem 0.85rem;
            font-weight: 500;
            transition: all 0.22s cubic-bezier(0.4, 0, 0.2, 1);
        }

        [data-testid="stSidebar"] button[kind="secondary"]:hover,
        [data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover {
            background-color: rgba(59, 130, 246, 0.12);
            border-color: rgba(59, 130, 246, 0.28);
            transform: translateX(5px);
        }

        [data-testid="stSidebar"] button[kind="primary"],
        [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
            justify-content: flex-start;
            background: linear-gradient(90deg, rgba(37, 99, 235, 0.92) 0%, rgba(14, 165, 233, 0.88) 100%);
            border: 1px solid rgba(56, 189, 248, 0.45);
            border-radius: 10px;
            padding: 0.55rem 0.85rem;
            font-weight: 600;
            color: #ffffff;
            box-shadow: 0 4px 14px rgba(37, 99, 235, 0.28);
            transform: translateX(4px);
            transition: all 0.22s cubic-bezier(0.4, 0, 0.2, 1);
        }

        [data-testid="stSidebar"] button[kind="primary"]:hover,
        [data-testid="stSidebar"] [data-testid="stBaseButton-primary"]:hover {
            filter: brightness(1.06);
            transform: translateX(6px);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

MESES = [
    (1, 'Janeiro'),
    (2, 'Fevereiro'),
    (3, 'Março'),
    (4, 'Abril'),
    (5, 'Maio'),
    (6, 'Junho'),
    (7, 'Julho'),
    (8, 'Agosto'),
    (9, 'Setembro'),
    (10, 'Outubro'),
    (11, 'Novembro'),
    (12, 'Dezembro'),
]

TIPOS_CONTA_LABEL = {
    'CARTEIRA': 'Carteira',
    'CORRENTE': 'Conta Corrente',
    'POUPANCA': 'Poupança',
}

MENU_TELAS = [
    ('Dashboard', '📊  Dashboard'),
    ('Transações', '💸  Transações'),
    ('Contas', '🏦  Contas'),
    ('Orçamento', '🎯  Orçamento'),
    ('Cadastros', '⚙️  Cadastros'),
]

PALETA_CORES = [
    '#3b82f6',  # Azul
    '#10b981',  # Esmeralda
    '#f59e0b',  # Ambar
    '#8b5cf6',  # Violeta
    '#ec4899',  # Rosa
    '#06b6d4',  # Ciano
    '#f97316',  # Laranja
    '#14b8a6',  # Teal
    '#ef4444',  # Vermelho
    '#84cc16',  # Lima
]


def fmt_brl(valor):
    return f'R$ {float(valor):,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def fmt_data(valor):
    return valor.strftime('%d/%m/%Y') if hasattr(valor, 'strftime') else str(valor)


def iniciais_nome(nome):
    partes = [p for p in str(nome).strip().split() if p]
    if not partes:
        return '?'
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()


def estilo_badge(val):
    if val in ('ESTOUROU', 'DESPESA', 'Inativa'):
        return 'background-color: rgba(239, 68, 68, 0.16); color: #ef4444; font-weight: 600;'
    if val in ('OK', 'RECEITA', 'Ativa'):
        return 'background-color: rgba(16, 185, 129, 0.16); color: #10b981; font-weight: 600;'
    return ''


def estilo_valor_negativo(val):
    if isinstance(val, str) and val.startswith('R$ -'):
        return 'color: #ef4444; font-weight: 600;'
    return ''


def salvar(sql, params, ok='Salvo com sucesso'):
    try:
        execute(sql, params)
        st.session_state['msg_ok'] = ok
        st.rerun()
    except psycopg.Error as e:
        st.error(f'Erro do banco: {e}')


def cabecalho_com_mes(titulo, subtitulo, prefixo):
    hoje = date.today()
    st.session_state.setdefault('ano_sel', hoje.year)
    st.session_state.setdefault('mes_sel', hoje.month)

    col_titulo, col_mes, col_ano = st.columns([3.2, 1.15, 0.85], vertical_alignment='center')
    with col_titulo:
        st.title(titulo)
        st.markdown(f'<p class="subtitulo-pagina">{subtitulo}</p>', unsafe_allow_html=True)
    with col_mes:
        mes_idx = st.selectbox(
            'Mês',
            options=range(len(MESES)),
            index=st.session_state['mes_sel'] - 1,
            format_func=lambda i: MESES[i][1],
            key=f'{prefixo}_mes',
        )
    with col_ano:
        ano = st.number_input(
            'Ano',
            min_value=2000,
            max_value=2100,
            value=st.session_state['ano_sel'],
            step=1,
            key=f'{prefixo}_ano',
        )

    st.session_state['ano_sel'] = int(ano)
    st.session_state['mes_sel'] = MESES[mes_idx][0]
    return date(int(ano), MESES[mes_idx][0], 1)


def nome_mes_ano(mes_ref):
    return f'{MESES[mes_ref.month - 1][1]} de {mes_ref.year}'


def grafico_despesas_barras(df_desp_cat):
    df = df_desp_cat.copy()
    df['total'] = df['total'].astype(float)
    df['valor_fmt'] = df['total'].apply(fmt_brl)
    max_val = float(df['total'].max()) if not df.empty else 100.0

    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=6, size=24)
        .encode(
            x=alt.X(
                'total:Q',
                title='Valor gasto (R$)',
                scale=alt.Scale(domain=[0, max_val * 1.15]),
            ),
            y=alt.Y('categoria:N', sort='-x', title=None),
            color=alt.Color(
                'categoria:N',
                scale=alt.Scale(range=PALETA_CORES),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip('categoria:N', title='Categoria'),
                alt.Tooltip('valor_fmt:N', title='Total gasto'),
            ],
        )
        .properties(height=250)
    )
    st.altair_chart(chart, use_container_width=True)


def grafico_despesas_rosca(df_desp_cat):
    df = df_desp_cat.copy()
    df['total'] = df['total'].astype(float)
    soma = float(df['total'].sum())
    df['pct'] = (df['total'] / soma * 100) if soma > 0 else 0.0
    df['valor_fmt'] = df['total'].apply(fmt_brl)
    df['pct_fmt'] = df['pct'].apply(lambda p: f'{p:.1f}%')

    chart = (
        alt.Chart(df)
        .mark_arc(innerRadius=58, outerRadius=100, cornerRadius=5)
        .encode(
            theta=alt.Theta('total:Q', stack=True),
            color=alt.Color(
                'categoria:N',
                scale=alt.Scale(range=PALETA_CORES),
                legend=alt.Legend(title='Categoria', orient='right'),
            ),
            tooltip=[
                alt.Tooltip('categoria:N', title='Categoria'),
                alt.Tooltip('valor_fmt:N', title='Valor'),
                alt.Tooltip('pct_fmt:N', title='Participação'),
            ],
        )
        .properties(height=250)
    )
    st.altair_chart(chart, use_container_width=True)


def grafico_orcamento_comparativo(df_orc):
    linhas = []
    for _, r in df_orc.iterrows():
        limite = float(r['valor_limite'])
        realizado = float(r['realizado'])
        estourou = realizado > limite
        linhas.append(
            {
                'Categoria': r['categoria'],
                'Serie': 'Limite',
                'GrupoCor': 'Limite previsto',
                'Valor': limite,
                'ValorFmt': fmt_brl(limite),
            }
        )
        linhas.append(
            {
                'Categoria': r['categoria'],
                'Serie': 'Realizado',
                'GrupoCor': 'Realizado (Estourou)' if estourou else 'Realizado (OK)',
                'Valor': realizado,
                'ValorFmt': fmt_brl(realizado),
            }
        )

    df_plot = pd.DataFrame(linhas)
    max_val = float(df_plot['Valor'].max()) if not df_plot.empty else 100.0

    chart = (
        alt.Chart(df_plot)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
        .encode(
            x=alt.X('Categoria:N', title=None, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset('Serie:N', sort=['Limite', 'Realizado']),
            y=alt.Y(
                'Valor:Q',
                title='Valor (R$)',
                scale=alt.Scale(domain=[0, max_val * 1.15]),
            ),
            color=alt.Color(
                'GrupoCor:N',
                scale=alt.Scale(
                    domain=['Limite previsto', 'Realizado (OK)', 'Realizado (Estourou)'],
                    range=['#64748b', '#10b981', '#ef4444'],
                ),
                legend=alt.Legend(title=None, orient='top'),
            ),
            tooltip=[
                alt.Tooltip('Categoria:N', title='Categoria'),
                alt.Tooltip('GrupoCor:N', title='Indicador'),
                alt.Tooltip('ValorFmt:N', title='Valor'),
            ],
        )
        .properties(height=260)
    )
    st.altair_chart(chart, use_container_width=True)


def tela_dashboard(id_usuario):
    mes_ref = cabecalho_com_mes(
        'Dashboard',
        'Visão consolidada do mês, saldos por conta e acompanhamento do orçamento.',
        'dash',
    )

    df_resumo = query(
        """
        SELECT cat.tipo, SUM(t.valor) AS total
        FROM transacao t
        JOIN conta c ON c.id_conta = t.id_conta
        JOIN categoria cat ON cat.id_categoria = t.id_categoria
        WHERE c.id_usuario = %s
          AND t.data_transacao >= %s::date
          AND t.data_transacao < %s::date + INTERVAL '1 month'
        GROUP BY cat.tipo;
        """,
        (id_usuario, mes_ref, mes_ref),
    )

    totais = dict(zip(df_resumo['tipo'], df_resumo['total'])) if not df_resumo.empty else {}
    receitas = float(totais.get('RECEITA', 0))
    despesas = float(totais.get('DESPESA', 0))
    saldo_mes = receitas - despesas

    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.metric('Receitas do mês', fmt_brl(receitas))
    with c2:
        with st.container(border=True):
            st.metric('Despesas do mês', fmt_brl(despesas))
    with c3:
        with st.container(border=True):
            delta_txt = None
            if receitas > 0:
                pct_saldo = (saldo_mes / receitas) * 100
                delta_txt = f'{pct_saldo:+.1f}% da receita'
            st.metric('Saldo do mês', fmt_brl(saldo_mes), delta=delta_txt)

    df_desp_cat = query(
        """
        SELECT cat.nome AS categoria, SUM(t.valor) AS total
        FROM transacao t
        JOIN conta c ON c.id_conta = t.id_conta
        JOIN categoria cat ON cat.id_categoria = t.id_categoria
        WHERE c.id_usuario = %s
          AND cat.tipo = 'DESPESA'
          AND t.data_transacao >= %s::date
          AND t.data_transacao < %s::date + INTERVAL '1 month'
        GROUP BY cat.nome
        ORDER BY total DESC;
        """,
        (id_usuario, mes_ref, mes_ref),
    )

    col_g1, col_g2 = st.columns([1.2, 1])
    with col_g1:
        with st.container(border=True):
            st.subheader('Despesas por categoria')
            if df_desp_cat.empty:
                st.info(f'Nenhuma despesa registrada em {nome_mes_ano(mes_ref)}.')
            else:
                grafico_despesas_barras(df_desp_cat)

    with col_g2:
        with st.container(border=True):
            st.subheader('Distribuição das despesas')
            if df_desp_cat.empty:
                st.info(f'Nenhuma despesa registrada em {nome_mes_ano(mes_ref)}.')
            else:
                grafico_despesas_rosca(df_desp_cat)

    with st.container(border=True):
        st.subheader('Saldo por conta ativa')
        df_saldos = query(
            """
            SELECT nome, tipo, saldo_atual
            FROM vw_saldo_conta
            WHERE id_usuario = %s AND ativa
            ORDER BY nome;
            """,
            (id_usuario,),
        )
        if df_saldos.empty:
            st.info('Nenhuma conta ativa cadastrada.')
        else:
            saldo_total = float(df_saldos['saldo_atual'].astype(float).sum())
            df_show = df_saldos.copy()
            df_show['tipo'] = df_show['tipo'].map(TIPOS_CONTA_LABEL).fillna(df_show['tipo'])
            df_show['saldo_atual'] = df_show['saldo_atual'].apply(fmt_brl)
            df_show.columns = ['Conta', 'Tipo', 'Saldo atual']

            styled = df_show.style.map(estilo_valor_negativo, subset=['Saldo atual'])
            st.dataframe(styled, hide_index=True, use_container_width=True)
            st.caption(f'Saldo consolidado das contas ativas: **{fmt_brl(saldo_total)}**')

    with st.container(border=True):
        st.subheader(f'Orçamento × Realizado — {nome_mes_ano(mes_ref)}')

        df_orc = query(
            """
            SELECT cat.nome AS categoria,
                   i.valor_limite,
                   COALESCE(SUM(t.valor), 0) AS realizado,
                   i.valor_limite - COALESCE(SUM(t.valor), 0) AS restante
            FROM orcamento o
            JOIN item_orcamento i ON i.id_orcamento = o.id_orcamento
            JOIN categoria cat ON cat.id_categoria = i.id_categoria
            LEFT JOIN conta c ON c.id_usuario = o.id_usuario
            LEFT JOIN transacao t ON t.id_conta = c.id_conta
                                 AND t.id_categoria = i.id_categoria
                                 AND t.data_transacao >= o.mes_referencia
                                 AND t.data_transacao < o.mes_referencia + INTERVAL '1 month'
            WHERE o.id_usuario = %s AND o.mes_referencia = %s
            GROUP BY cat.nome, i.valor_limite
            ORDER BY cat.nome;
            """,
            (id_usuario, mes_ref),
        )

        if df_orc.empty:
            st.info(
                f'Nenhum orçamento definido para {nome_mes_ano(mes_ref)}. '
                'Acesse a tela Orçamento para configurar os limites.'
            )
        else:
            df_orc['status'] = df_orc.apply(
                lambda r: 'ESTOUROU' if r['realizado'] > r['valor_limite'] else 'OK',
                axis=1,
            )
            estouros = int((df_orc['status'] == 'ESTOUROU').sum())
            total_cats = len(df_orc)
            if estouros > 0:
                st.warning(f'{estouros} de {total_cats} categorias ultrapassaram o limite neste mês.')
            else:
                st.success(f'Todas as {total_cats} categorias estão dentro do limite previsto.')

            grafico_orcamento_comparativo(df_orc)

            df_show = df_orc.copy()
            df_show['uso'] = df_show.apply(
                lambda r: f'{(float(r["realizado"]) / float(r["valor_limite"]) * 100):.0f}%',
                axis=1,
            )
            df_show['valor_limite'] = df_show['valor_limite'].apply(fmt_brl)
            df_show['realizado'] = df_show['realizado'].apply(fmt_brl)
            df_show['restante'] = df_show['restante'].apply(fmt_brl)
            df_show = df_show[['categoria', 'valor_limite', 'realizado', 'restante', 'uso', 'status']]
            df_show.columns = ['Categoria', 'Limite', 'Realizado', 'Restante', 'Uso', 'Status']

            styled_orc = (
                df_show.style
                .map(estilo_badge, subset=['Status'])
                .map(estilo_valor_negativo, subset=['Restante'])
            )
            st.dataframe(styled_orc, hide_index=True, use_container_width=True)


def tela_transacoes(id_usuario):
    mes_ref = cabecalho_com_mes(
        'Transações',
        'Consulte o extrato mensal, registre novas movimentações ou remova lançamentos.',
        'tx',
    )

    tab_extrato, tab_nova = st.tabs(['Extrato do mês', 'Nova transação'])

    with tab_extrato:
        df_tx = query(
            """
            SELECT t.id_transacao, t.data_transacao, c.nome AS conta,
                   cat.nome AS categoria, cat.tipo, t.descricao, t.valor
            FROM transacao t
            JOIN conta c ON c.id_conta = t.id_conta
            JOIN categoria cat ON cat.id_categoria = t.id_categoria
            WHERE c.id_usuario = %s
              AND t.data_transacao >= %s::date
              AND t.data_transacao < %s::date + INTERVAL '1 month'
            ORDER BY t.data_transacao DESC;
            """,
            (id_usuario, mes_ref, mes_ref),
        )

        if df_tx.empty:
            st.info(f'Nenhuma transação registrada em {nome_mes_ano(mes_ref)}.')
        else:
            rec_mes = float(df_tx.loc[df_tx['tipo'] == 'RECEITA', 'valor'].astype(float).sum())
            desp_mes = float(df_tx.loc[df_tx['tipo'] == 'DESPESA', 'valor'].astype(float).sum())

            m1, m2, m3 = st.columns(3)
            with m1:
                with st.container(border=True):
                    st.metric('Lançamentos no mês', str(len(df_tx)))
            with m2:
                with st.container(border=True):
                    st.metric('Total receitas', fmt_brl(rec_mes))
            with m3:
                with st.container(border=True):
                    st.metric('Total despesas', fmt_brl(desp_mes))

            with st.container(border=True):
                df_show = df_tx.copy()
                df_show['data_transacao'] = df_show['data_transacao'].apply(fmt_data)
                df_show['descricao'] = df_show['descricao'].fillna('—')
                df_show['valor'] = df_show['valor'].apply(fmt_brl)
                df_show.columns = ['ID', 'Data', 'Conta', 'Categoria', 'Tipo', 'Descrição', 'Valor']

                styled_tx = df_show.style.map(estilo_badge, subset=['Tipo'])
                st.dataframe(styled_tx, hide_index=True, use_container_width=True)

            with st.expander('Excluir uma transação'):
                opcoes_del = {
                    f"#{int(r['id_transacao'])} — {fmt_data(r['data_transacao'])} | "
                    f"{r['descricao'] or r['categoria']} ({fmt_brl(r['valor'])})": int(r['id_transacao'])
                    for _, r in df_tx.iterrows()
                }
                col_sel, col_btn = st.columns([3, 1])
                with col_sel:
                    tx_lbl = st.selectbox(
                        'Selecione a transação',
                        list(opcoes_del.keys()),
                        label_visibility='collapsed',
                    )
                with col_btn:
                    if st.button('Excluir', use_container_width=True):
                        id_excluir = opcoes_del[tx_lbl]
                        salvar(
                            """
                            DELETE FROM transacao
                            WHERE id_transacao = %s
                              AND id_conta IN (SELECT id_conta FROM conta WHERE id_usuario = %s);
                            """,
                            (id_excluir, id_usuario),
                            ok=f'Transação #{id_excluir} excluída.',
                        )

    with tab_nova:
        df_contas = query(
            """
            SELECT id_conta, nome, tipo
            FROM conta
            WHERE id_usuario = %s AND ativa = TRUE
            ORDER BY nome;
            """,
            (id_usuario,),
        )
        df_cats = query(
            """
            SELECT id_categoria, nome, tipo
            FROM categoria
            ORDER BY tipo, nome;
            """
        )

        with st.container(border=True):
            st.subheader('Registrar nova movimentação')
            if df_contas.empty:
                st.warning('Cadastre ou reative uma conta na tela Contas antes de registrar transações.')
            elif df_cats.empty:
                st.warning('Cadastre categorias na tela Cadastros antes de registrar transações.')
            else:
                contas_map = {
                    f"{r['nome']} ({TIPOS_CONTA_LABEL.get(r['tipo'], r['tipo'])})": int(r['id_conta'])
                    for _, r in df_contas.iterrows()
                }
                cats_map = {
                    f"{r['nome']} — {r['tipo']}": int(r['id_categoria'])
                    for _, r in df_cats.iterrows()
                }

                with st.form('form_transacao', clear_on_submit=True):
                    c1, c2 = st.columns(2)
                    with c1:
                        conta_lbl = st.selectbox('Conta (apenas ativas)', list(contas_map.keys()))
                        valor = st.number_input('Valor (R$)', min_value=0.01, step=10.00, format='%.2f')
                    with c2:
                        cat_lbl = st.selectbox('Categoria', list(cats_map.keys()))
                        data_tx = st.date_input('Data', value=date.today(), format='DD/MM/YYYY')

                    descricao = st.text_input(
                        'Descrição (opcional)',
                        max_chars=150,
                        placeholder='Ex.: Supermercado, Aluguel, Salário...',
                    )

                    if st.form_submit_button('Registrar transação', type='primary'):
                        salvar(
                            """
                            INSERT INTO transacao (id_conta, id_categoria, descricao, valor, data_transacao)
                            VALUES (%s, %s, %s, %s, %s);
                            """,
                            (
                                contas_map[conta_lbl],
                                cats_map[cat_lbl],
                                descricao.strip() or None,
                                Decimal(str(valor)),
                                data_tx,
                            ),
                            ok='Transação registrada com sucesso.',
                        )
                st.caption('O tipo (receita ou despesa) é definido automaticamente pela categoria escolhida.')


def tela_contas(id_usuario):
    st.title('Contas')
    st.markdown(
        '<p class="subtitulo-pagina">Gerencie carteiras, contas correntes e poupanças com saldo calculado em tempo real.</p>',
        unsafe_allow_html=True,
    )

    df_contas = query(
        """
        SELECT id_conta, nome, tipo, ativa, saldo_atual
        FROM vw_saldo_conta
        WHERE id_usuario = %s
        ORDER BY ativa DESC, nome;
        """,
        (id_usuario,),
    )

    col_lista, col_form = st.columns([1.65, 1])

    with col_lista:
        with st.container(border=True):
            st.subheader('Contas cadastradas')
            if df_contas.empty:
                st.info('Nenhuma conta cadastrada para este usuário.')
            else:
                df_show = df_contas[['nome', 'tipo', 'ativa', 'saldo_atual']].copy()
                df_show['tipo'] = df_show['tipo'].map(TIPOS_CONTA_LABEL).fillna(df_show['tipo'])
                df_show['ativa'] = df_show['ativa'].map({True: 'Ativa', False: 'Inativa'})
                df_show['saldo_atual'] = df_show['saldo_atual'].apply(fmt_brl)
                df_show.columns = ['Conta', 'Tipo', 'Status', 'Saldo atual']

                styled_contas = (
                    df_show.style
                    .map(estilo_badge, subset=['Status'])
                    .map(estilo_valor_negativo, subset=['Saldo atual'])
                )
                st.dataframe(styled_contas, hide_index=True, use_container_width=True)

        if not df_contas.empty:
            with st.container(border=True):
                st.subheader('Ativar ou inativar conta')
                opcoes = {
                    f"{r['nome']} ({TIPOS_CONTA_LABEL.get(r['tipo'], r['tipo'])}) — {'Ativa' if r['ativa'] else 'Inativa'}": (
                        int(r['id_conta']),
                        bool(r['ativa']),
                    )
                    for _, r in df_contas.iterrows()
                }
                c_sel, c_btn = st.columns([2.2, 1])
                with c_sel:
                    conta_sel = st.selectbox(
                        'Selecione a conta',
                        list(opcoes.keys()),
                        label_visibility='collapsed',
                    )
                id_sel, esta_ativa = opcoes[conta_sel]
                rotulo_btn = 'Inativar conta' if esta_ativa else 'Reativar conta'
                with c_btn:
                    if st.button(rotulo_btn, use_container_width=True):
                        salvar(
                            """
                            UPDATE conta
                            SET ativa = NOT ativa
                            WHERE id_conta = %s AND id_usuario = %s;
                            """,
                            (id_sel, id_usuario),
                            ok='Status da conta atualizado.',
                        )
                st.caption('Contas inativas preservam o histórico, mas não aparecem para novas transações.')

    with col_form:
        with st.container(border=True):
            st.subheader('Nova conta')
            with st.form('form_conta', clear_on_submit=True):
                nome = st.text_input('Nome da conta', max_chars=60, placeholder='Ex.: Banco Digital')
                tipo = st.selectbox(
                    'Tipo',
                    ['CARTEIRA', 'CORRENTE', 'POUPANCA'],
                    format_func=lambda t: TIPOS_CONTA_LABEL[t],
                )
                saldo_inicial = st.number_input('Saldo inicial (R$)', value=0.00, step=50.00, format='%.2f')

                if st.form_submit_button('Cadastrar conta', type='primary', use_container_width=True):
                    if not nome.strip():
                        st.warning('Informe o nome da conta.')
                    else:
                        salvar(
                            """
                            INSERT INTO conta (id_usuario, nome, tipo, saldo_inicial)
                            VALUES (%s, %s, %s, %s);
                            """,
                            (id_usuario, nome.strip(), tipo, Decimal(str(saldo_inicial))),
                            ok='Conta cadastrada com sucesso.',
                        )


def tela_orcamento(id_usuario):
    mes_ref = cabecalho_com_mes(
        'Orçamento',
        'Defina limites mensais por categoria de despesa e mantenha os gastos sob controle.',
        'orc',
    )

    df_orc = query(
        """
        SELECT id_orcamento
        FROM orcamento
        WHERE id_usuario = %s AND mes_referencia = %s;
        """,
        (id_usuario, mes_ref),
    )

    if df_orc.empty:
        with st.container(border=True):
            st.subheader(f'Sem orçamento para {nome_mes_ano(mes_ref)}')
            st.write('Crie o orçamento deste mês para começar a definir limites por categoria de despesa.')
            if st.button(f'Criar orçamento de {nome_mes_ano(mes_ref)}', type='primary'):
                salvar(
                    """
                    INSERT INTO orcamento (id_usuario, mes_referencia)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING;
                    """,
                    (id_usuario, mes_ref),
                    ok='Orçamento criado com sucesso.',
                )
        return

    id_orcamento = int(df_orc.iloc[0]['id_orcamento'])

    df_itens = query(
        """
        SELECT i.id_categoria, cat.nome AS categoria, i.valor_limite
        FROM item_orcamento i
        JOIN categoria cat ON cat.id_categoria = i.id_categoria
        WHERE i.id_orcamento = %s
        ORDER BY cat.nome;
        """,
        (id_orcamento,),
    )

    col_lista, col_form = st.columns([1.45, 1])

    with col_lista:
        with st.container(border=True):
            st.subheader(f'Limites de {nome_mes_ano(mes_ref)}')
            if df_itens.empty:
                st.info('Nenhum limite definido ainda. Adicione uma categoria ao lado.')
            else:
                total_orcado = float(df_itens['valor_limite'].astype(float).sum())
                df_show = df_itens[['categoria', 'valor_limite']].copy()
                df_show['valor_limite'] = df_show['valor_limite'].apply(fmt_brl)
                df_show.columns = ['Categoria', 'Valor limite']
                st.dataframe(df_show, hide_index=True, use_container_width=True)
                st.caption(f'Total orçado no mês: **{fmt_brl(total_orcado)}**')

        with st.expander('Remover limite ou excluir orçamento do mês'):
            if not df_itens.empty:
                st.markdown('**Remover categoria do orçamento**')
                itens_map = {r['categoria']: int(r['id_categoria']) for _, r in df_itens.iterrows()}
                c_sel, c_btn = st.columns([2, 1])
                with c_sel:
                    cat_del = st.selectbox(
                        'Categoria a remover',
                        list(itens_map.keys()),
                        label_visibility='collapsed',
                    )
                with c_btn:
                    if st.button('Excluir item', use_container_width=True):
                        salvar(
                            """
                            DELETE FROM item_orcamento
                            WHERE id_orcamento = %s AND id_categoria = %s;
                            """,
                            (id_orcamento, itens_map[cat_del]),
                            ok='Item removido do orçamento.',
                        )
                st.divider()

            st.markdown('**Excluir orçamento completo do mês**')
            st.caption('Remove o orçamento e todos os seus itens automaticamente (ON DELETE CASCADE).')
            if st.button('Excluir orçamento completo'):
                salvar(
                    'DELETE FROM orcamento WHERE id_orcamento = %s;',
                    (id_orcamento,),
                    ok='Orçamento excluído com sucesso.',
                )

    with col_form:
        with st.container(border=True):
            st.subheader('Definir ou alterar limite')
            df_cats_desp = query(
                """
                SELECT id_categoria, nome
                FROM categoria
                WHERE tipo = 'DESPESA'
                ORDER BY nome;
                """
            )
            if df_cats_desp.empty:
                st.warning('Cadastre categorias de DESPESA primeiro.')
            else:
                cats_map = {r['nome']: int(r['id_categoria']) for _, r in df_cats_desp.iterrows()}
                with st.form('form_item_orc'):
                    cat_nome = st.selectbox('Categoria (somente DESPESA)', list(cats_map.keys()))
                    valor_limite = st.number_input(
                        'Valor limite (R$)', min_value=0.01, step=50.00, format='%.2f'
                    )
                    if st.form_submit_button('Salvar limite', type='primary', use_container_width=True):
                        salvar(
                            """
                            INSERT INTO item_orcamento (id_orcamento, id_categoria, valor_limite)
                            VALUES (%s, %s, %s)
                            ON CONFLICT (id_orcamento, id_categoria)
                            DO UPDATE SET valor_limite = EXCLUDED.valor_limite;
                            """,
                            (id_orcamento, cats_map[cat_nome], Decimal(str(valor_limite))),
                            ok='Limite salvo com sucesso.',
                        )
                st.caption('Se a categoria já tiver limite neste mês, o valor será atualizado.')


def tela_cadastros():
    st.title('Cadastros')
    st.markdown(
        '<p class="subtitulo-pagina">Cadastre usuários do sistema e mantenha o catálogo compartilhado de categorias.</p>',
        unsafe_allow_html=True,
    )

    tab_usr, tab_cat = st.tabs(['Usuários', 'Categorias'])

    with tab_usr:
        col_f, col_t = st.columns([1, 1.6])
        with col_f:
            with st.container(border=True):
                st.subheader('Novo usuário')
                with st.form('form_usuario', clear_on_submit=True):
                    nome_u = st.text_input('Nome completo', max_chars=100, placeholder='Ex.: Carla Mendes')
                    email_u = st.text_input('E-mail', max_chars=120, placeholder='carla@email.com')
                    if st.form_submit_button('Cadastrar usuário', type='primary', use_container_width=True):
                        if not nome_u.strip() or not email_u.strip():
                            st.warning('Preencha nome e e-mail.')
                        else:
                            salvar(
                                'INSERT INTO usuario (nome, email) VALUES (%s, %s);',
                                (nome_u.strip(), email_u.strip()),
                                ok='Usuário cadastrado com sucesso.',
                            )
        with col_t:
            with st.container(border=True):
                st.subheader('Usuários cadastrados')
                df_u = query(
                    'SELECT id_usuario, nome, email, data_cadastro FROM usuario ORDER BY nome;'
                )
                if df_u.empty:
                    st.info('Nenhum usuário cadastrado.')
                else:
                    df_show = df_u.copy()
                    df_show['data_cadastro'] = df_show['data_cadastro'].apply(fmt_data)
                    df_show.columns = ['ID', 'Nome', 'E-mail', 'Cadastro']
                    st.dataframe(df_show, hide_index=True, use_container_width=True)

    with tab_cat:
        col_f, col_t = st.columns([1, 1.6])
        with col_f:
            with st.container(border=True):
                st.subheader('Nova categoria')
                with st.form('form_categoria', clear_on_submit=True):
                    nome_c = st.text_input('Nome da categoria', max_chars=60, placeholder='Ex.: Investimentos')
                    tipo_c = st.selectbox('Tipo', ['DESPESA', 'RECEITA'])
                    if st.form_submit_button('Cadastrar categoria', type='primary', use_container_width=True):
                        if not nome_c.strip():
                            st.warning('Informe o nome da categoria.')
                        else:
                            salvar(
                                'INSERT INTO categoria (nome, tipo) VALUES (%s, %s);',
                                (nome_c.strip(), tipo_c),
                                ok='Categoria cadastrada com sucesso.',
                            )
        with col_t:
            with st.container(border=True):
                st.subheader('Catálogo de categorias')
                df_c = query('SELECT id_categoria, nome, tipo FROM categoria ORDER BY tipo, nome;')
                if df_c.empty:
                    st.info('Nenhuma categoria cadastrada.')
                else:
                    df_show = df_c.copy()
                    df_show.columns = ['ID', 'Categoria', 'Tipo']
                    styled_cat = df_show.style.map(estilo_badge, subset=['Tipo'])
                    st.dataframe(styled_cat, hide_index=True, use_container_width=True)


def render_brand_sidebar():
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-logo">FC</div>
            <div>
                <p class="brand-title">FinControl</p>
                <p class="brand-sub">Controle Financeiro Pessoal</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    st.session_state.setdefault('tela_ativa', 'Dashboard')

    with st.sidebar:
        render_brand_sidebar()

    df_usuarios = query('SELECT id_usuario, nome, email FROM usuario ORDER BY nome;')

    if 'msg_ok' in st.session_state:
        st.success(st.session_state.pop('msg_ok'))

    if df_usuarios.empty:
        st.sidebar.info('Cadastre o primeiro usuário para liberar as demais telas.')
        tela_cadastros()
        return

    usuarios_map = {
        r['nome']: (int(r['id_usuario']), r['email'])
        for _, r in df_usuarios.iterrows()
    }
    nomes_usuarios = list(usuarios_map.keys())

    with st.sidebar:
        slot_perfil = st.empty()
        with st.expander('Trocar usuário', expanded=False):
            usuario_nome = st.selectbox(
                'Selecione o usuário',
                nomes_usuarios,
                label_visibility='collapsed',
            )

        id_usuario, usuario_email = usuarios_map[usuario_nome]
        slot_perfil.markdown(
            f"""
            <div class="user-card">
                <div class="user-avatar">{iniciais_nome(usuario_nome)}</div>
                <div class="user-info">
                    <p class="user-name">{usuario_nome}</p>
                    <p class="user-email">{usuario_email}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="nav-label">Menu</div>', unsafe_allow_html=True)
        for chave, rotulo in MENU_TELAS:
            ativo = st.session_state['tela_ativa'] == chave
            if st.button(
                rotulo,
                key=f'nav_{chave}',
                type='primary' if ativo else 'secondary',
                use_container_width=True,
            ):
                if not ativo:
                    st.session_state['tela_ativa'] = chave
                    st.rerun()

    tela = st.session_state['tela_ativa']
    if tela == 'Dashboard':
        tela_dashboard(id_usuario)
    elif tela == 'Transações':
        tela_transacoes(id_usuario)
    elif tela == 'Contas':
        tela_contas(id_usuario)
    elif tela == 'Orçamento':
        tela_orcamento(id_usuario)
    elif tela == 'Cadastros':
        tela_cadastros()


if __name__ == '__main__':
    main()