import httpx


class InstagramAPIError(Exception):
    pass


class InstagramClient:
    def __init__(self, user_id: str, token: str, graph_version: str, media_limit: int = 50):
        self.user_id = user_id
        self.token = token
        self.graph_version = graph_version
        self.media_limit = media_limit

    def get_creator_media(self, username: str) -> list[dict]:
        fields = (
            f"business_discovery.username({username})"
            "{username,media.limit(" + str(self.media_limit) + ")"
            "{id,caption,media_type,media_url,permalink,thumbnail_url,"
            "timestamp,like_count,comments_count}}"
        )
        url = f"https://graph.facebook.com/{self.graph_version}/{self.user_id}"
        try:
            response = httpx.get(
                url,
                params={"fields": fields, "access_token": self.token},
                timeout=15,
            )
        except httpx.HTTPError as exc:
            raise InstagramAPIError(f"Falha de rede ao consultar @{username}: {exc}") from exc

        data = response.json()
        if response.status_code != 200 or "error" in data:
            message = data.get("error", {}).get("message", "erro desconhecido")
            raise InstagramAPIError(f"Erro ao consultar @{username}: {message}")

        discovery = data.get("business_discovery")
        if not discovery:
            raise InstagramAPIError(f"@{username} nao encontrada ou nao e conta Business/Creator")

        return discovery.get("media", {}).get("data", [])
