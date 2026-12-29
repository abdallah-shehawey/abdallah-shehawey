# Redraws the pictures in README.md. What they say is in assets/data.py.
#
#   make            everything that needs no network, Python's standard library only
#   make activity   the contribution capture and the instrument cluster, into output/
#                   (needs `gh auth login`)
#   make posts      the blog list in README.md
#   make banner     the ASCII portrait and the icons (needs pillow and numpy)
#
# The project animations in assets/art are drawn by the portfolio's repo (npm run readme-art);
# `make` only puts the cards around them.

PYTHON ?= python3

.PHONY: all activity posts banner

all:
	$(PYTHON) assets/make-lcd.py
	$(PYTHON) assets/make-v2x.py
	$(PYTHON) assets/make-projects.py
	$(PYTHON) assets/make-pinout.py
	$(PYTHON) assets/make-skills.py
	$(PYTHON) assets/make-journey.py

activity:
	$(PYTHON) assets/make-activity.py output
	$(PYTHON) assets/make-cluster.py output

posts:
	$(PYTHON) assets/update-posts.py

banner:
	$(PYTHON) assets/make-banner.py
