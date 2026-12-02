BUILD = build
BOOKNAME = TenStepsToLinuxSurvival
SLIDESNAME = TenStepsToLinuxSurvivalSlides
CHAPTERS = metadata.yaml Step-1.md Step00.md Step01.md Step02.md Step03.md Step04.md Step05.md Step06.md Step07.md Step08.md Step09.md Step10.md Appendices.md Colophon.md
GUIDENAME = TenStepsToLinuxSurvivalStudyGuide
CURRNAME = TenStepsToLinuxSurvivalCurriculum
PUB = course/publishing
GUIDE_PARTS = start files search editor network operations admin
GUIDE_SOURCES = course/study-guide/front-matter.md $(foreach p,$(GUIDE_PARTS),course/study-guide/$(p).md)
# Pandoc takes the LAST value of a metadata key: the book's metadata.yaml comes
# first and supplies the author, rights, language and subject; the volume's own
# file then sets its title, subtitle, date and description.
GUIDE = metadata.yaml $(PUB)/studyguide.yaml $(GUIDE_SOURCES)
CURRICULUM = metadata.yaml $(PUB)/curriculum.yaml $(PUB)/curriculum-front.md course/curriculum.md
SLIDES = metadata.yaml Slides-1.md Slides00.md Slides01.md Slides02.md Slides03.md Slides04.md Slides05.md Slides06.md Slides07.md Slides08.md Slides09.md Slides10.md
TOC = --toc --toc-depth=3 --standalone -V lof -V toc-title="Table of Contents"
COVER_IMAGE = images/Merv.jpg
LATEX_CLASS = book
SYNTAX = --no-highlight
PDF_ENGINE = xelatex
# Companion volumes: same engine, class, page and fonts as the book. The
# differences: one-sided pages (no blank versos, since they are read on screen)
# and a slanted copy of DejaVu Serif for emphasis, because the family often has
# no italic installed and the guide marks its labels with emphasis.
COMPANION_TOC = --toc --toc-depth=3 --standalone -V toc-title="Table of Contents"
COMPANION_EPUB = $(COMPANION_TOC) --no-highlight --epub-cover-image=$(COVER_IMAGE) --split-level=2 --css=$(PUB)/companion.css
COMPANION_PDF = $(COMPANION_TOC) --pdf-engine=$(PDF_ENGINE) -H $(PUB)/header-companion.tex -V linkcolor=black -V toccolor=black -V urlcolor=black -V citecolor=black -V hidelinks=true -V links-as-notes=true -V documentclass=$(LATEX_CLASS) -V classoption=oneside -V fontsize=10pt -V geometry:"margin=1in, paperwidth=7in, paperheight=9in" -V mainfont="DejaVu Serif" -V mainfontoptions="ItalicFont={DejaVu Serif},ItalicFeatures={FakeSlant=0.2},BoldItalicFont={DejaVu Serif Bold},BoldItalicFeatures={FakeSlant=0.2}" -V sansfont="DejaVu Sans" -V monofont="$(MONOFONT)" --to=latex
COMPANION_DEPS = $(PUB)/links.lua $(PUB)/companion.css $(PUB)/header-companion.tex
# Ubuntu Mono ships as a variable font on current Ubuntu; xdvipdfmx cannot embed it.
# Override with MONOFONT="Ubuntu Mono" where a static copy is installed.
MONOFONT = DejaVu Sans Mono

all: markdown book slides companions

book: epub html pdf markdown

# The study guide and the curriculum: a PDF and an EPUB each (see
# course/publishing/README.md). The book and slides do not depend on them.
companions: guide curriculum

guide: $(BUILD)/pdf/$(GUIDENAME).pdf $(BUILD)/epub/$(GUIDENAME).epub

curriculum: $(BUILD)/pdf/$(CURRNAME).pdf $(BUILD)/epub/$(CURRNAME).epub

clean:
	rm -r $(BUILD)

debug: markdown

epub: $(BUILD)/epub/$(BOOKNAME).epub

html: $(BUILD)/html/$(BOOKNAME).html

pdf: $(BUILD)/pdf/$(BOOKNAME).pdf

slides: beamer

beamer: $(BUILD)/slides/beamer/$(SLIDESNAME).pdf

markdown: $(BUILD)/markdown/$(BOOKNAME).md

$(BUILD)/epub/$(BOOKNAME).epub: $(CHAPTERS)
	mkdir -p $(BUILD)/epub
	mkdir -p $(BUILD)/epub/images
	cp images/* $(BUILD)/epub/images/.
	pandoc $(TOC) $(SYNTAX) --epub-cover-image=$(COVER_IMAGE) -o $@ $^
	-~/KindleGen/kindlegen $(BUILD)/epub/$(BOOKNAME).epub

$(BUILD)/html/$(BOOKNAME).html: $(CHAPTERS)
	mkdir -p $(BUILD)/css
	cp css/* $(BUILD)/css/.
	mkdir -p $(BUILD)/html
	mkdir -p $(BUILD)/html/images
	cp images/* $(BUILD)/html/images/.
	pandoc $(TOC) $(SYNTAX) -V css="../css/styles.css" --number-offset=-2 --to=html5 -o $@ $^

$(BUILD)/markdown/$(BOOKNAME).md: $(CHAPTERS)
	mkdir -p $(BUILD)/markdown
	mkdir -p $(BUILD)/markdown/images
	cp images/* $(BUILD)/markdown/images/.
	pandoc $(TOC) $(SYNTAX) --standalone --to=gfm-footnotes -o $@ $^
	cp $(BUILD)/markdown/$(BOOKNAME).md README.md

$(BUILD)/pdf/$(BOOKNAME).pdf: $(CHAPTERS)
	mkdir -p $(BUILD)/pdf
	pandoc $(TOC) --highlight-style="tango" --pdf-engine=$(PDF_ENGINE) -H header.tex -B before.tex -A after.tex -V linkcolor=black -V toccolor=black -V urlcolor=black -V citecolor=black -V hidelinks=true -V links-as-notes=true -V documentclass=$(LATEX_CLASS) -V fontsize=10pt -V geometry:"margin=1in, paperwidth=7in, paperheight=9in" -V mainfont="DejaVu Serif" -V sansfont="DejaVu Sans" -V monofont="$(MONOFONT)" --to=latex -o $(BUILD)/pdf/$(BOOKNAME).tex $^
	xelatex -output-directory=$(BUILD)/pdf $(BUILD)/pdf/$(BOOKNAME).tex
	makeindex -s indexstyle.ist $(BUILD)/pdf/$(BOOKNAME)
	xelatex -output-directory=$(BUILD)/pdf $(BUILD)/pdf/$(BOOKNAME)

# Intermediates (.tex, .aux, .log, .toc) go in a scratch folder that is removed
# after a good build, so no companion intermediate stays in the checkout.
$(BUILD)/pdf/$(GUIDENAME).pdf: $(GUIDE) $(COMPANION_DEPS)
	mkdir -p $(BUILD)/pdf
	rm -rf $(BUILD)/pdf/work-guide && mkdir -p $(BUILD)/pdf/work-guide
	pandoc $(COMPANION_PDF) --lua-filter=$(PUB)/links.lua -M volume=guide -o $(BUILD)/pdf/work-guide/$(GUIDENAME).tex $(GUIDE)
	xelatex -interaction=nonstopmode -halt-on-error -output-directory=$(BUILD)/pdf/work-guide $(BUILD)/pdf/work-guide/$(GUIDENAME).tex
	xelatex -interaction=nonstopmode -halt-on-error -output-directory=$(BUILD)/pdf/work-guide $(BUILD)/pdf/work-guide/$(GUIDENAME).tex
	cp $(BUILD)/pdf/work-guide/$(GUIDENAME).pdf $@
	rm -rf $(BUILD)/pdf/work-guide

$(BUILD)/pdf/$(CURRNAME).pdf: $(CURRICULUM) $(COMPANION_DEPS)
	mkdir -p $(BUILD)/pdf
	rm -rf $(BUILD)/pdf/work-curriculum && mkdir -p $(BUILD)/pdf/work-curriculum
	pandoc $(COMPANION_PDF) --lua-filter=$(PUB)/links.lua -M volume=curriculum -o $(BUILD)/pdf/work-curriculum/$(CURRNAME).tex $(CURRICULUM)
	xelatex -interaction=nonstopmode -halt-on-error -output-directory=$(BUILD)/pdf/work-curriculum $(BUILD)/pdf/work-curriculum/$(CURRNAME).tex
	xelatex -interaction=nonstopmode -halt-on-error -output-directory=$(BUILD)/pdf/work-curriculum $(BUILD)/pdf/work-curriculum/$(CURRNAME).tex
	cp $(BUILD)/pdf/work-curriculum/$(CURRNAME).pdf $@
	rm -rf $(BUILD)/pdf/work-curriculum

$(BUILD)/epub/$(GUIDENAME).epub: $(GUIDE) $(COMPANION_DEPS)
	mkdir -p $(BUILD)/epub
	pandoc $(COMPANION_EPUB) --lua-filter=$(PUB)/links.lua -M volume=guide -o $@ $(GUIDE)

$(BUILD)/epub/$(CURRNAME).epub: $(CURRICULUM) $(COMPANION_DEPS)
	mkdir -p $(BUILD)/epub
	pandoc $(COMPANION_EPUB) --lua-filter=$(PUB)/links.lua -M volume=curriculum -o $@ $(CURRICULUM)

$(BUILD)/slides/beamer/$(SLIDESNAME).pdf: $(SLIDES)
	mkdir -p $(BUILD)/slides
	mkdir -p $(BUILD)/slides/beamer
	pandoc $(SYNTAX) -V theme=Hannover --to=beamer --pdf-engine=$(PDF_ENGINE) -V classoption="aspectratio=169" -V mainfont="DejaVu Serif" -V sansfont="DejaVu Sans" -V monofont="$(MONOFONT)" --standalone --embed-resources -o $@ $^

.PHONY: all book clean debug epub html pdf slides beamer markdown companions guide curriculum
