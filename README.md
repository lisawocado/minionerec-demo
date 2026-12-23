# MiniOneRec demo

Open the demo: https://lisawocado.github.io/minionerec-demo/

[![A shopper's recommendations with vLLM-GR's Constraint Table, then without it: 9 of the 10 are not products](demo.gif)](https://lisawocado.github.io/minionerec-demo/)

New here? [Watch the whole story](https://lisawocado.github.io/minionerec-demo/story.mp4) (one minute, no sound).

A shelf holds what a shopper bought. The list below it shows ten recommendations and changes
with every step: leave a purchase out, add one, reorder them, or mark a product as out of stock.

**It is a recording.** The answers are real, but no model runs behind this page. They were saved
on December 22, 2026 from [MiniOneRec](https://github.com/AkaliKong/MiniOneRec) running on
[vLLM-GR](https://github.com/vllm-project/vllm-gr) with one NVIDIA L4. The page offers only the
steps that have a saved answer. The numbers are places in the list, not probabilities.

To run it live, see the
[demo's code and guide](https://github.com/lisawocado/vllm-gr/tree/minionerec-demo/examples/online_serving/demo).
To see your own model here instead, [add one Python file](https://github.com/lisawocado/vllm-gr/blob/minionerec-demo/examples/online_serving/demo/README.md#add-your-model).
How the answers were checked is in the
[results of that run](https://github.com/lisawocado/minionerec-vllm-gr-results/tree/main/2026-12-22-l4-demo).

## Credits

- Products and purchase histories: Amazon review data 2018, from Jianmo Ni, Jiacheng Li and Julian
  McAuley, "Justifying recommendations using distantly-labeled reviews and fine-grained aspects",
  EMNLP 2019, as prepared by MiniOneRec. The histories carry no names or IDs of people.
- Model: MiniOneRec, Apache-2.0.
- The page's code is Apache-2.0, see [LICENSE](LICENSE). That does not cover the product names,
  which belong to their owners. This page is not connected with Amazon or any brand in it.

If you want something removed, please open an issue.
