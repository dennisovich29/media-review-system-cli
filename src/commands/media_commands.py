from models.media import Media
from services.media_service import MediaService


def register_media_commands(*_a, **_kw):
    pass


# ── helpers ──────────────────────────────────────────────────────

def _print_media_table(items: list[Media]):
    if not items:
        print("No media found.")
        return
    hdr = (
        f"{'ID':<5} {'Type':<10} {'Name':<28} {'Genre':<12} "
        f"{'Creator':<22} {'Studio/Album':<22} {'Year':<6} {'Seasons'}"
    )
    print(hdr)
    print("-" * len(hdr))
    for m in items:
        seasons_str = str(m.seasons) if m.seasons else "-"
        year_str = str(m.release_year) if m.release_year else "-"
        print(
            f"{m.id:<5} {m.media_type:<10} {m.name:<28} {m.genre:<12} "
            f"{(m.creator or '-'):<22} {(m.studio or '-'):<22} "
            f"{year_str:<6} {seasons_str}"
        )


# ── handlers ─────────────────────────────────────────────────────

def handle_list_media(args, media_service: MediaService):
    media_type = getattr(args, "type", None)
    items = media_service.list_media(media_type=media_type)
    _print_media_table(items)


def handle_search(args, media_service: MediaService):
    title = args.search
    results = media_service.search_by_title(title)
    if not results:
        print(f"No media matching '{title}'.")
        return
    _print_media_table(results)
