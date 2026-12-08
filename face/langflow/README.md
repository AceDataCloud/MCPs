# Face Transform for Langflow

Install the standalone component in the same Python environment as Langflow, restart the server, and find **Face Transform** on the canvas.

```sh
python -m pip install lfx-acedatacloud-face-transform
lfx extension list
```

Open [Ace Applications](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen). Copy an application key using **Manage Keys**, check the face API permissions and balance, and save it in Langflow Global Variables as a Credential named `ACEDATACLOUD_API_KEY`. Bind it to the component.

| Action | API route | Image inputs | Additional route parameters |
| --- | --- | --- | --- |
| `keypoints` | `/face/analyze` | Image URL | Optional `mode`, `face_model_version`, `need_rotate_detection` |
| `beautify` | `/face/beautify` | Image URL | Optional `smoothing`, `whitening`, `face_lifting`, `eye_enlarging` |
| `age` | `/face/change-age` | Image URL | `age_infos`, such as `[{"age": 35}]`. Each target age is 10–80. |
| `gender` | `/face/change-gender` | Image URL | `gender_infos`, such as `[{"gender": 1}]`. Use direction `0` or `1` and an optional `face_rect` with numeric coordinates. |
| `swap` | `/face/swap` | Source face URL and Target image URL | Optional `timeout`, `callback_url`, `async` |
| `cartoon` | `/face/cartoon` | Image URL | Leave empty. |
| `liveness` | `/face/detect-live` | Image URL | Optional `face_model_version` of `3.0`. |

For a first request use **keypoints**, supply an authorized HTTPS image URL and run the component once. The result is returned as Langflow Data. An asynchronous swap can return a task ID; retain it for lookup and avoid submitting the same action twice. Check [service access](https://platform.acedata.cloud/console/applications?utm_source=pypi&utm_medium=referral&utm_campaign=evergreen) before execution.

The bundled standalone example is lfx_acedatacloud_face_transform/examples/face_transform.json. Existing flows using the aggregate `ace_data_cloud` bundle still require their original installation.

## Source and releases

[Canonical Langflow source](https://github.com/AceDataCloud/MCPs/tree/main/face/langflow) · [Service mirror](https://github.com/AceDataCloud/FaceTransformMCP/tree/main/langflow) · [PyPI](https://pypi.org/project/lfx-acedatacloud-face-transform/). Build this directory with `python -m build`. For agent tools, connect the existing [MCP server](https://github.com/AceDataCloud/FaceTransformMCP#readme).
