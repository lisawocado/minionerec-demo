# MiniOneRec demo

Open the demo: https://lisawocado.github.io/minionerec-demo/

[![MiniOneRec writes product codes piece by piece. With vLLM-GR's Constraint Table, all ten recommendations are products; without it, 9 of the 10 are not](demo.gif)](https://lisawocado.github.io/minionerec-demo/)

A shelf holds what a shopper bought. The list below it shows ten recommendations and changes
with every step: leave a purchase out, reorder them, mark a product as out of stock, or start with
an empty shelf and add your own.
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

To get live answers, [run it on your own GPU](#run-it-on-your-own-gpu). How it works is in the
[demo's code and guide](https://github.com/lisawocado/vllm-gr/tree/minionerec-demo/examples/online_serving/demo).
The code is not part of vLLM-GR yet. It is in two open pull requests:
[#1286](https://github.com/vllm-project/vllm-gr/pull/1286), and
[#1289](https://github.com/vllm-project/vllm-gr/pull/1289) for the video games.
To see your own model here instead, [add one Python file](https://github.com/lisawocado/vllm-gr/blob/minionerec-demo/examples/online_serving/demo/README.md#add-your-model).
How MiniOneRec's answers were checked is in the
[results of that run](https://github.com/lisawocado/minionerec-vllm-gr-results/tree/main/2026-12-22-l4-demo).

## Run it on your own GPU

**This setup has not been run on a GPU yet.** It should work: it uses the versions, settings and
server command of the demo's run on an NVIDIA L4. Without a GPU, we checked the install, the model
download, the page and stopping it, with a stand-in on the CPU for vLLM-GR's server. The notebook
also ran that way in Jupyter and in Google's Colab image. Still open: starting the real server on a
GPU from here, and the page inside Colab itself. If something fails, please
[open an issue](https://github.com/lisawocado/minionerec-demo/issues).

It installs everything, downloads MiniOneRec and starts the page with live answers. Allow about ten
minutes (our estimate). Pick one way:

- **Google Colab**, in the browser. It needs paid compute units, because the free T4 GPU is too old.
  [Open the notebook in Colab](https://colab.research.google.com/github/lisawocado/minionerec-demo/blob/main/run/minionerec_demo.ipynb)
  and follow its three steps.
- **Your own Linux computer or server**, or Windows with WSL 2. Run these two lines, then open the
  address they print:

  ```bash
  git clone --depth 1 https://github.com/lisawocado/minionerec-demo
  python3 minionerec-demo/run/run_demo.py
  ```

- **Your own Jupyter**, with a GPU: open [the notebook](run/minionerec_demo.ipynb) there and run all
  cells.

You need an NVIDIA GPU of the RTX 30 series or newer (A10, A100, L4 and H100 are fine too), 8 GB of
free GPU memory, driver 580 or newer, and 15 GB of free disk space. The model used 7 GB on an L4
(24 GB) that was limited to about 8 GB. A real 8 GB card is untested.
With 20 GB of GPU memory, the page also gets the switch "Only products in the store". For the other
store, add `--store industrial` to the second line.

Everything goes into one new folder, `minionerec-demo-files`. To remove it all, delete that folder.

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
