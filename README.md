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
- image (`IMG-Models/`), 53 models:
  `alibaba/qwen-image-2.1`, `alibaba/qwen-image-3.0-pro`, `alibaba/wan-2.7-image`, `alibaba/wan-2.7-image-pro`,
  `alibaba/z-image-turbo`, `bfl/flux-2-flex`, `bfl/flux-2-klein-4b`, `bfl/flux-2-max`, `bfl/flux-2-pro`,
  `bfl/flux-3-image`, `bfl/flux-3-image-klein`, `bfl/flux-3.1-image`, `bfl/flux-3.1-image-fast`,
  `bfl/flux-kontext-pro`, `bfl/flux-pro-1.1`, `bfl/flux-pro-1.1-ultra`, `bytedance/seedream-4.5`,
  `bytedance/seedream-5.0`, `bytedance/seedream-5.0-flash`, `bytedance/seedream-5.0-pro`, `bytedance/seedream-5.5`,
  `google/gemini-2.5-flash-image`, `google/gemini-3.1-flash-lite-image`, `google/nano-banana-2`,
  `google/nano-banana-2.1`, `google/nano-banana-3`, `google/nano-banana-pro`, `ideogram/ideogram-4.5`,
  `ideogram/ideogram-4.6`, `klingai/kling-image-4.0`, `krea/krea-3`, `meta/muse-image-1.0`, `meta/muse-image-2.0`,
  `microsoft/mai-image-2.6`, `microsoft/mai-image-2.6-flash`, `microsoft/mai-image-2.7`,
  `microsoft/mai-image-2.7-flash`, `midjourney/midjourney-v8.2`, `minimax/minimax-h3-image`,
  `minimax/minimax-h3-image-highspeed`, `openai/gpt-image-2`, `openai/gpt-image-2.5-flare`,
  `openai/gpt-image-2.5-sunburst`, `openai/gpt-image-2.6-flare`, `openai/gpt-image-2.6-sunburst`,
  `prodia/flux-fast-schnell`, `recraft/recraft-v3`, `recraft/recraft-v4.1`, `recraft/recraft-v4.1-flash`,
  `recraft/recraft-v4.1-flash-v2`, `spacexai/grok-imagine-image`, `spacexai/grok-imagine-image-2.0`,
  `tencent/hy-image-3.5-preview`.

`python scripts/refresh_models.py` rewrites the TOMLs and standby profiles from what Yir sells today (it needs
`YIR_API_KEY`; `--contracts DIR` reads saved contracts instead).

Each TOML's `[inputs.<type>]` tables copy the contract: the reference roles and parameter values each input type
(`text`, `image`, `reference`, ...) takes. A prompt alone runs as `text`; pictures run as a start (and end) frame where
the model takes one, otherwise as reference pictures, beside any reference slots; the slots run as `reference`. Only the
chosen type's parameters, with its allowed values, are sent.

A run submits a Job with an `Idempotency-Key` (`POST /v1/videos/generations` or `/v1/images/generations`), long-polls
`GET /v1/jobs/{id}/status?wait=20`, reads the Job and downloads `result.files[0].url` at once (it is temporary).
The gateway is `https://gateway.yir.ai` unless a profile sets `base_url`.

MIT licence.
