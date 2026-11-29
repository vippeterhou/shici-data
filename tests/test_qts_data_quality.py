import json
from collections import defaultdict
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
    texts_by_poem = defaultdict(list)
    for record in records:
        texts_by_poem[record["author"], record["title"]].append(
            "".join(record["paragraphs"])
        )

    def assert_reading(author: str, title: str, reading: str) -> None:
        assert any(reading in text for text in texts_by_poem[author, title])

    assert_reading("韓愈", "月蝕詩效玉川子作", "旗旄衛毿㲚")
    assert_reading("黃滔", "寄少常盧同年", "青緺換鹿裘。狂歌")
    assert_reading("寒山", "詩三百三首·其一百十二", "世濁作𦎔羺，時清為騄耳")
    assert_reading("李白", "相和歌辭：梁甫吟", "大人𡸣屼當安之")
    assert_reading("劉禹錫", "和牛相公南溪醉歌見寄", "坼蓮含露紅𧞋襜")
    assert_reading("盧仝", "月蝕詩", "萬國赤子𧥄𧥄生魚頭")
    assert_reading("盧仝", "月蝕詩", "虛眨鬼眼明䆕䆷")
    assert_reading("盧仝", "觀放魚歌", "時白噴雪鯽鯉𦛇")
    assert_reading("盧仝", "小婦吟", "小婦哆㖷上高堂")
    assert_reading("元稹", "有酒十章", "月輪滅缺星𥋝盯")
    for title in {
        "自問",
        "晚桃花",
        "夜宴惜別",
        "無夢",
        "閑吟二首·其二",
        "苦熱",
        "戲和微之答竇七行軍之作",
        "日高臥",
        "府中夜賞",
        "和夢得冬日晨興",
        "齋居",
        "與諸道者同遊二室至九龍潭作",
        "履道池上作",
        "六十拜河南尹",
    }:
        texts = texts_by_poem["白居易", title]
        assert texts
        assert all(not text.endswith("主") for text in texts)
    assert_reading("白居易", "府中夜賞", "緋紗燭下水平流")
