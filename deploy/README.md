# Deployment notes

## Official dictionaries and article assets

The repository only tracks the official list JSON files under `public/list/` (194 word dictionaries, 4 article dictionaries).

The full dictionary payload (~418 MB) and article audio (~614 MB) are too large for Git and are synced separately to the server:

```bash
sudo mkdir -p /var/www/typewords-static
sudo chown ubuntu:www-data /var/www/typewords-static
python3 scripts/sync-official-assets.py --dest /var/www/typewords-static --workers 12
python3 scripts/generate-dict-covers.py \
  --list /var/www/typewords-static/list/word.json \
  --out /var/www/typewords-static/imgs/covers/dicts
sudo chown -R ubuntu:www-data /var/www/typewords-static
sudo chmod -R u+rwX,g+rX,o-rwx /var/www/typewords-static
```

Generated dictionary covers are also committed under `public/imgs/covers/dicts/` (~776 KB) so local development shows them without running the sync.

The script downloads from the official sources:

- `https://files.typewords.cc/list/{word,article,recommend_word,recommend_article}.json`
- `https://files.typewords.cc/dicts/{language}/{word|article}/{url}`
- `https://files.typewords.cc/sound/article/...`
- `https://typewords.cc/imgs/covers/...`

For local development, run the same script with `--dest public` to populate `public/dicts`, `public/sound/article` and `public/imgs/covers`.

nginx serves these directories directly from `/var/www/typewords-static` (`/list/`, `/dicts/`, `/imgs/covers/`, `/sound/article/`), so rebuilding the Nuxt app does not copy the large assets into `.output/public`.
