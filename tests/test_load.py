from pipeline import config
from pipeline.extract import ler_json
from pipeline.load import carregar, consultar
from pipeline.transform import transformar_lavouras, transformar_municipios


def test_carga_e_views(tmp_path):
    db = tmp_path / "teste.db"
    lavouras = transformar_lavouras(ler_json(config.RAW_DIR / "pam_pb_lavouras_2014_2023.json"))
    municipios = transformar_municipios(ler_json(config.RAW_DIR / "pam_pb_municipios_2019_2023.json"))
    carregar(lavouras, municipios, db)

    ranking = consultar("SELECT * FROM vw_ranking_lavouras WHERE ano = 2023 ORDER BY posicao", db)
    assert ranking.iloc[0]["produto"] == "Cana-de-açúcar"
    assert abs(ranking["participacao_pct"].sum() - 100) < 0.1

    evolucao = consultar("SELECT * FROM vw_evolucao_valor WHERE ano = 2014", db)
    assert evolucao["variacao_pct"].isna().all()  # primeiro ano não tem base de comparação

    top = consultar("SELECT * FROM vw_top_municipios WHERE ano = 2023 AND posicao = 1", db)
    assert len(top) == 1
