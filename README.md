# MiniOneRec demo

Open the demo: https://lisawocado.github.io/minionerec-demo/

[![MiniOneRec writes product codes piece by piece. With vLLM-GR's Constraint Table, all ten recommendations are products; without it, 9 of the 10 are not](demo.gif)](https://lisawocado.github.io/minionerec-demo/)

A shelf holds what a shopper bought. The list below it shows ten recommendations and changes
with every step: leave a purchase out, add one, reorder them, or mark a product as out of stock.
Two models take turns on the same page: MiniOneRec for two stores, and another author's model for
video games.

Made by [Lisa W. (@lisawocado)](https://github.com/lisawocado).

## Videos

All are short and have no sound.

- [The whole story](https://lisawocado.github.io/minionerec-demo/story.mp4), one minute: start here.
- [How it works and what was checked](https://lisawocado.github.io/minionerec-demo/reviewers.mp4),
  45 seconds, for vLLM-GR maintainers.
- [What the Constraint Table does](https://lisawocado.github.io/minionerec-demo/maintainers.mp4),
  40 seconds.
- [Can I run this myself?](https://lisawocado.github.io/minionerec-demo/engineers.mp4), 36 seconds,
  for engineers.
- [A second model on the same page](https://lisawocado.github.io/minionerec-demo/models.mp4),
  52 seconds, for people who build models.
- [What it gets wrong](https://lisawocado.github.io/minionerec-demo/limits.mp4), 41 seconds.

You may share the videos if you credit Lisa W. (@lisawocado), see [Credits](#credits).

## It is a recording

The answers are real, but no model runs behind this page. They were saved on December 22, 2026
from [MiniOneRec](https://github.com/AkaliKong/MiniOneRec) and Eugene Yan's
[Semantic ID Qwen3 8B](https://huggingface.co/eugeneyan/semantic-id-qwen3-8b-video-games), running
on [vLLM-GR](https://github.com/vllm-project/vllm-gr) with one NVIDIA L4. The page offers only the
steps that have a saved answer. The numbers are places in the list, not probabilities.

To run it live, see the
[demo's code and guide](https://github.com/lisawocado/vllm-gr/tree/minionerec-demo/examples/online_serving/demo).
To see your own model here instead, [add one Python file](https://github.com/lisawocado/vllm-gr/blob/minionerec-demo/examples/online_serving/demo/README.md#add-your-model).
How MiniOneRec's answers were checked is in the
[results of that run](https://github.com/lisawocado/minionerec-vllm-gr-results/tree/main/2026-12-22-l4-demo).

## Credits

- Page and videos: Lisa W. (@lisawocado). The code is Apache-2.0, see [LICENSE](LICENSE). The videos
  and GIFs are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):
  share or adapt them, with credit to "Lisa W. (@lisawocado)". Both licenses cover only this work,
  not the products' names, the model or the data below.
- Models: MiniOneRec, and Semantic ID Qwen3 8B with its product codes by Eugene Yan. Both are
  Apache-2.0.
- Products and purchase histories: Amazon review data 2018, from Jianmo Ni, Jiacheng Li and Julian
  McAuley, "Justifying recommendations using distantly-labeled reviews and fine-grained aspects",
  EMNLP 2019, as prepared by MiniOneRec. For video games: Amazon Reviews 2023, from Yupeng Hou,
  Jiacheng Li, Zhankui He, An Yan, Xiusi Chen and Julian McAuley, "Bridging Language and Items for
  Retrieval and Recommendation", arXiv:2403.03952, 2024. The histories carry no names or IDs of
  people.
- The product names belong to their owners. This page is not connected with Amazon or any brand in it.

If you want something removed, please open an issue.
