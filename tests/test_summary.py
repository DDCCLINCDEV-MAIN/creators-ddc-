from app.services.summary import STATUS_ATRASADO, STATUS_COMPLETO, STATUS_EM_ANDAMENTO, status_for_month


def test_status_completo_when_count_meets_goal():
    assert status_for_month(3, 3, "2024-01", "America/Sao_Paulo") == STATUS_COMPLETO


def test_status_em_andamento_for_current_month_below_goal():
    from app.services.summary import current_month_ref

    month = current_month_ref("America/Sao_Paulo")
    assert status_for_month(1, 3, month, "America/Sao_Paulo") == STATUS_EM_ANDAMENTO


def test_status_atrasado_for_past_month_below_goal():
    assert status_for_month(1, 3, "2000-01", "America/Sao_Paulo") == STATUS_ATRASADO
