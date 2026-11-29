# Real user material

[English workflow](workflow.md) · [中文](../materials.md)

**Definition:** pixels brought in from the real world rather than generated or rendered by the producer. Examples include footage, real photos, webpage/app screenshots, screen recordings, video played inside a layout, and composited logos or product photos. Obtain the original files for a remake; **do not replace this requirement with "generate it with AI."**

**Separate reference material from embedded material.** A product, logo, or person shown in AI video, a digital-human scene, or a 3D render has model-generated or rendered pixels. It is recorded in `material.references` and the report's reference-material list, to be supplied as a model reference image, such as the provider's `@图片N` tag. A product filmed in live action is a prop and is also recorded as a reference.

## How the tool labels material

| Location | Evidence or source | Label and qualification |
|---|---|---|
| Whole frame | Live action | Live-action footage |
| Whole frame | Screen capture | Screen recording, or a screenshot when static |
| Whole frame | Still image or still-image motion whose source is a photo/screenshot | Real photo or screenshot |
| Whole frame | Still image of unknown origin, without a VLM | Image material, real versus AI unconfirmed; not counted as confirmed real material |
| Embedded in code/screen/3D/rendered cards | High grayscale entropy, photographic texture without flat fills, outside caption bands | Photo/image material, **real versus AI unconfirmed**; a template can contain an AI image, so visual confirmation is needed |
| Embedded in a rendered image | Light panel with at least six small-text regions in a frame | Interface screenshot, counted as real material |
| Embedded in a rendered image | Motion inside a region while the surrounding layout stays still | Embedded clip or screen recording |

VLM entries with `embedded_assets.is_real_material=true` are handled according to the base image. On a rendered layout, code scene, screen capture, or still image, they count as embedded assets. A VLM's `real_footage` entry is called an embedded video clip, because the clip could itself be AI-generated. On AI video, digital humans, or live action, and for products/logos/people in 3D scenes, they become reference material.

## Known misses

- Dark, translucent photos used as an atmosphere layer, such as a NASA background in a mediank layout, have too little texture contrast for deterministic detection. Inspect the background of dark templates.
- Dark-theme webpage screenshots lack the light-panel clue. Look for browser or interface frames.
- Small logos and product images overlaid on live-action or AI imagery depend on VLM review. The deterministic layer avoids embedding detection over photographic bases because it produces too many false positives.

## Stock-footage inserts

City aerials, time lapses, landscapes, business people, and hand close-ups unrelated to the main subject are often bought from a footage library. The tool labels them as live-action footage. If visual review suggests stock, say so in `description` and list it separately from the creator's own footage. For a remake, the user can obtain a similar licensed clip rather than supplying the source file.

Apply the same distinction to `film_footage`: identify the matching film segment and explain that commercial use needs permission. Do not present it as the user's own material.

## How to deliver the list

For every item, state the shot ID, time, material type, image location, description, and what the user must supply for the remake.

