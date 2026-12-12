TEMPLATES := $(wildcard templates/*)

.PHONY: all clean test

all:
	@for dir in $(TEMPLATES); do \
		echo "==> $$dir"; \
		$(MAKE) -C $$dir || exit 1; \
	done

clean:
	@for dir in $(TEMPLATES); do \
		echo "==> $$dir"; \
		$(MAKE) -C $$dir clean; \
	done

test:
	python3 -m unittest discover -s tests -v
