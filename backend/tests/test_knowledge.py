from satark import knowledge


def unavailable(texts):
    raise ConnectionError("Ollama is not running")


def test_search_works_without_the_embedding_model(client, monkeypatch):
    monkeypatch.setattr(knowledge, "embed", unavailable)
    knowledge.load()
    found = knowledge.search_advice("electricity bill disconnection")
    assert "electricity" in f"{found[0]['title']} {found[0]['text']}".lower()
    assert knowledge.similar_reports("Your account is blocked") == []
