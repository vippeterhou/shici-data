import json
from pathlib import Path


ROOT = Path(__file__).parents[1]
QTS_DIRECTORY = ROOT / "raw" / "qts"


def load_qts_records() -> list[dict[str, object]]:
    return [
        record
        for path in sorted(QTS_DIRECTORY.glob("*.json"))
        for record in json.loads(path.read_text(encoding="utf-8"))
    ]


def test_qts_has_no_punctuation_only_paragraphs_or_double_stops() -> None:
    for record in load_qts_records():
        for paragraph in record["paragraphs"]:
            assert paragraph != "。"
            assert "。。" not in paragraph


def test_qts_merged_li_he_record_is_split() -> None:
    records = load_qts_records()
    titles = {record["title"] for record in records if record["author"] == "李賀"}

    assert "畫角東城" in titles
    assert {
        f"謝秀才有妾縞練改從於人秀才引留之不得後生感憶座人製詩嘲謝賀復繼四首·其{number}"
        for number in "一二三四"
    } <= titles


def test_qts_confirmed_text_repairs_are_present() -> None:
    records = load_qts_records()
    text_by_title = {
        record["title"]: "".join(record["paragraphs"]) for record in records
    }

    assert "旗旄衛毿㲚" in text_by_title["月蝕詩效玉川子作"]
    assert "青緺換鹿裘。狂歌" in text_by_title["寄少常盧同年"]
    assert "世濁作𦎔羺，時清為騄耳" in text_by_title["詩三百三首·其一百十二"]
