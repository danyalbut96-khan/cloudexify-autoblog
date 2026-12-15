from autoblog.state import StateStore, SupabaseStateStore


class _Response:
    status_code = 200

    def __init__(self, payload=None):
        self.payload = payload if payload is not None else []

    def json(self):
        return self.payload


class _Session:
    def __init__(self):
        self.posts = []
        self.get_params = None
        self.post_params = None
        self.post_headers = None

    def get(self, url, **kwargs):
        self.get_params = kwargs.get("params")
        return _Response([{"title": "Existing Story"}])

    def post(self, url, **kwargs):
        self.posts.append(kwargs.get("json"))
        self.post_params = kwargs.get("params")
        self.post_headers = kwargs.get("headers")
        return _Response([])


def test_local_state_normalizes_titles_and_replaces_existing_record(tmp_path):
    path = tmp_path / "state.json"
    store = StateStore(path)
    store.record({"title": "A  Story", "category": "Guides"}, {"status": "draft", "post": {"id": 1}})
    store.record({"title": "A Story", "category": "Guides"}, {"status": "published", "post": {"id": 2}})
    assert store.titles() == {"a story"}
    reloaded = StateStore(path)
    assert len(reloaded.data["published"]) == 1
    assert reloaded.data["published"][0]["post_id"] == 2


def test_supabase_state_reads_and_upserts_by_blog_and_normalized_title():
    session = _Session()
    store = SupabaseStateStore(
        blog_key="finance-blog",
        url="https://project.supabase.co",
        service_role_key="service-role-test-key",
        session=session,
    )
    assert store.titles() == {"existing story"}
    store.record(
        {"title": "New Story", "category": "Guides"},
        {"status": "draft", "post": {"id": 15, "url": "https://blog.example/new-story"}},
    )
    assert session.get_params["blog_key"] == "eq.finance-blog"
    assert session.post_params["on_conflict"] == "blog_key,title_key"
    assert session.posts[0][0]["blog_key"] == "finance-blog"
    assert session.posts[0][0]["title_key"] == "new story"
    assert "service-role-test-key" in session.post_headers["Authorization"]
