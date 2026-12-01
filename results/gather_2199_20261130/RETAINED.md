# Retained source copies

The ignored `generated/` folder retains public source copies for later source verification and a short Aalto audio segment for an audio-capable reader. It includes the small, unverified museum machine-transcription draft as a locator for a later audio-capable reader. The museum audio, decoded WAV, downloaded model and installer cache were removed after use. These three files individually exceed 1 MiB; their hashes are only local copy identifiers, not authentication of the original publishers.

| File | Bytes | SHA-256 | Retrieval |
| --- | ---: | --- | --- |
| `generated/harva.html` | 2,221,735 | `f7db477ffd92a9a8bb6bf29f05ccb1950baf156e373c9a11de02472601f008cc` | `curl -fsSL 'https://asiasanasto.fi/kirjat/2181-harva-uno-suomalaisten-muinaisusko' -o generated/harva.html` |
| `generated/parpola.pdf` | 1,206,155 | `beb6f063b65344fd8800990ff2c5681922761765256126fc2ae1f7fbdd7dc47f` | `curl -fsSL 'https://tuhat.helsinki.fi/ws/portalfiles/portal/127257482/Parpola_A_2006._Sampomyyttien_arjalainen_tausta._FS_C_Carpelan_168_189.pdf' -o generated/parpola.pdf` |
| `generated/aalto-section.m4a` | 1,133,531 | `99791d512354b8486b44bcdc42c0dc37458b39522a1fef6fe6108fbcca04232d` | `yt-dlp --ignore-config --no-playlist -f 'bestaudio[ext=m4a]/bestaudio' --download-sections '*01:39:20-01:40:30' -o 'generated/aalto-section.%(ext)s' 'https://www.youtube.com/watch?v=Mr3E_voEG8Y'` with the `imageio-ffmpeg` executable passed via `--ffmpeg-location`. The section has not been heard by this executor. |

Commands assume the current directory is this receipt's directory; `yt-dlp` and `imageio-ffmpeg` were installed in the permitted virtual environment. Public web sources can change, so later retrieval need not reproduce the same bytes. No Eye inputs or sealed files are retained here.
