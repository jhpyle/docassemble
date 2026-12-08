import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).parents[1] / 'docassemble_base'))
from docassemble.base.thread_context import empty_globals, global_context
from docassemble.base.util import DALazyTableTemplate, DATableText


@pytest.mark.parametrize('mapping', [False, True])
@pytest.mark.parametrize('show_incomplete', [False, True])
def test_literal_cell_in_markdown_and_export(mapping, show_incomplete):
    name = 'A\\B | `name` **text** &#96; <em>literal</em>\nsecond line'
    with global_context(empty_globals()) as context:
        table = DALazyTableTemplate('people_table')
        table.userdict = {'people': {'first': name} if mapping else [name], 'DATableText': DATableText}
        table.tempvars = {}
        table.table_info = SimpleNamespace(
            row='people', header=[Mock(text=lambda _: 'Name'), Mock(text=lambda _: 'Action')],
            column=['DATableText(row_item)', repr('[Edit](/edit)')], is_editable=True,
            require_gathered=True, show_incomplete=show_incomplete, filter_expression=None,
            sort_key=None, sort_reverse=None, indent='', table_width=200,
        )
        row = BeautifulSoup(context.markdown.convert(table.content), 'html.parser').tbody.tr
        assert row.td.get_text() == name
        assert row.a['href'] == '/edit'
        assert table.header_and_contents() == (['Name'], [[name]])
