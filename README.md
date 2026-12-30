# engine-yir

A Yir (https://yir.ai) engine for the host app's Generators: one key (`YIR_API_KEY`) for the image and video models Yir routes, with Yir's own failover between channels.

One TOML per model under `engine_yir/endpoints/`, from Yir's model contracts
(`GET https://gateway.yir.ai/v1/models/<creator>/<model>?view=contract`):

- video (`VID-Models/`), 62 models:
  `alibaba/happyhorse-1.1`, `alibaba/happywan`, `alibaba/happywan-prime`, `alibaba/wan-2.6`, `alibaba/wan-2.7`,
  `alibaba/wan-3.0`, `alibaba/wan-3.0-prime`, `bfl/flux-3-max`, `bfl/flux-3-video`, `bfl/flux-3.1-video`,
  `bfl/flux-3.1-video-fast`, `bytedance/omnihuman-2.0`, `bytedance/seedance-1.0-pro-fast`, `bytedance/seedance-2.0`,
  `bytedance/seedance-2.0-fast`, `bytedance/seedance-2.0-mini`, `bytedance/seedance-2.5`,
  `bytedance/seedance-2.5-flash`, `bytedance/seedance-2.6`, `bytedance/seedance-2.6-flash`,
  `bytedance/video-upscaler`, `google/gemini-omni-1.1-flash`, `google/gemini-omni-1.2-flash`,
  `google/veo-3.1-fast-generate-001`, `google/veo-3.1-generate-001`, `google/veo-3.1-lite-generate-001`,
  `heygen/avatar-iv`, `heygen/heygen-avatar-6-turbo`, `heygen/heygen-video-1`,
  `higgsfield/genjutsu-1.0-motion-transfer`, `higgsfield/genjutsu-1.0-object-swap`,
  `higgsfield/genjutsu-light-1.0-object-swap`, `klingai/kling-2.6`, `klingai/kling-3.0`, `klingai/kling-3.0-omni`,
  `klingai/kling-4.0`, `klingai/kling-4.0-flash`, `klingai/kling-4.5-preview`, `lightricks/ltx-2.5-fast`,
  `lightricks/ltx-2.5-pro`, `meituan/longcat-avatar-1.6`, `meta/muse-video`, `meta/muse-video-2.0`,
  `minimax/h3-max-turbo`, `minimax/hailuo-2.3`, `minimax/hailuo-2.3-fast`, `minimax/minimax-h3`,
  `minimax/minimax-h3-highspeed`, `minimax/minimax-h3-lite`, `minimax/minimax-h3-max`, `pixverse/pixverse-v6`,
  `pixverse/pixverse-v7`, `pruna/p-video-avatar`, `pruna/p-video-replace`, `sand-ai/magi-2`, `sand-ai/magi-2.5`,
  `skywork-ai/skyreels-v4-fast`, `spacexai/grok-imagine-video`, `spacexai/grok-imagine-video-1.5`,
  `spacexai/grok-imagine-video-1.5-lite`, `topaz/proteus`, `topaz/starlight-precise-2.6`;
- image (`IMG-Models/`): `minimax/minimax-h3-image`, `minimax/minimax-h3-image-highspeed`.

`python scripts/refresh_models.py` rewrites the video TOMLs and standby profiles from what Yir sells today (it needs
`YIR_API_KEY`; `--contracts DIR` reads saved contracts instead). The image TOMLs are written by hand.

Each TOML's `[inputs.<type>]` tables copy the contract: the reference roles and parameter values each input type
(`text`, `image`, `reference`) takes. A prompt alone runs as `text`; pictures run as a start (and end) frame where the
model takes one, otherwise as reference pictures, beside any reference slots; the slots run as `reference`. Only the
chosen type's parameters, with its allowed values, are sent.

A run submits a Job with an `Idempotency-Key` (`POST /v1/videos/generations` or `/v1/images/generations`), long-polls
`GET /v1/jobs/{id}/status?wait=20`, reads the Job and downloads `result.files[0].url` at once (it is temporary).
The gateway is `https://gateway.yir.ai` unless a profile sets `base_url`.

MIT licence.
