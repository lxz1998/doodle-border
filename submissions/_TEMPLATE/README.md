# meta.json 怎么写

复制本目录的 `meta.json` 到自己那一版，改值。没有的写 `unknown` / `null` / `[]`，**不要编**。

| 字段 | 谁填 | 说明 |
|---|---|---|
| `model` | 收卷的人 | 你核到的模型名与档位；核不到写 `unknown` |
| `model_claimed` | 模型 | 它自己说的型号，原话照抄；没说就 `null`（只作线索，判定不认） |
| `channel` | 收卷的人 | `free-web` / `paid-web` / `api` / `relay` / `local` / `unknown` |
| `tools` | 收卷的人 | `code-exec`、`no-code-exec`、`web-browse`、`saw-reference-image` 等 |
| `reconstructed` | 收卷的人 | `none` 原样 / `partial` 有人补改过（写 `reconstruction_note`）/ `code-not-received` 只收到图没代码 |
| `human_verdict` | 判分的人 | `pending` / `pass` / `fail`，提交者不要自己填 `pass` |

为什么不让模型自报型号：模型不知道自己版本、同模型不同入口能力不同、还会顺着题面编。署名归收卷的人。
