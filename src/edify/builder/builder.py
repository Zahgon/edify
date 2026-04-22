import re
from copy import deepcopy as clone

from .errors import can_not_call_se
from .errors import can_not_end_while_building_root_exp
from .errors import cannot_create_duplicate_named_group
from .errors import cannot_define_start_after_end
from .errors import end_input_already_defined
from .errors import ignore_se
from .errors import invalid_total_capture_groups_index
from .errors import must_be_a_string
from .errors import must_be_instance
from .errors import must_be_integer_greater_than_zero
from .errors import must_be_one_character
from .errors import must_be_positive_integer
from .errors import must_be_single_character
from .errors import must_have_a_smaller_value
from .errors import name_not_valid
from .errors import named_group_does_not_exist
from .errors import start_input_already_defined
# from .helpers.core import deep_copy
# from .errors import unable_to_quantify
from .helpers.core import apply_subexpression_defaults
from .helpers.core import assertion
from .helpers.core import create_stack_frame
from .helpers.core import escape_special
from .helpers.core import fuse_elements
from .helpers.quantifiers import quantifier_table
from .helpers.regex_vars import named_group_regex
from .helpers.t import t


class RegexBuilder:
    """Regular Expression Builder Class."""

    state = {}

    def __init__(self):
        self.state = {
            'has_defined_start': False,
            'has_defined_end': False,
            'flags': {
                'A': False,
                'D': False,
                'I': False,
                'M': False,
                'S': False,
                'X': False,
            },
            'stack': [create_stack_frame(t['root'])],
            'named_groups': [],
            'total_capture_groups': 0,
        }

    def ascii_only(self):
        pass

    def debug(self):
        pass

    def ignore_case(self):
        next = clone(self)
        next.state['flags']['I'] = True
        return next

    def multi_line(self):
        next = clone(self)
        next.state['flags']['M'] = True
        return next

    def dot_all(self):
        pass

    def verbose(self):
        pass

    def get_current_frame(self):
        return self.state['stack'][len(self.state['stack']) - 1]

    def get_current_element_array(self):
        return self.get_current_frame()['elements']

    def match_element(self, type_fn):
        next = clone(self)
        next.get_current_element_array().append(next.apply_quantifier(type_fn))
        return next

    def apply_quantifier(self, element):
        current_frame = self.get_current_frame()
        if current_frame['quantifier'] is not None:
            wrapped = current_frame['quantifier']['value'](element)
            current_frame['quantifier'] = None
            return wrapped
        return element

    def frame_creating_element(self, type_fn):
        pass

    def tracked_named_group(self, name):
        assertion(type(name) is str, must_be_a_string("Name", type(name)))
        assertion(len(name) > 0, must_be_one_character("Name"))
        assertion(name not in self.state['named_groups'], cannot_create_duplicate_named_group(name))
        assertion(re.compile(named_group_regex, re.I).match(name), name_not_valid(name))
        self.state['named_groups'].append(name)

    def capture(self):
        next = clone(self)
        new_frame = create_stack_frame(t['capture'])
        next.state['stack'].append(new_frame)
        next.state['total_capture_groups'] += 1
        return next

    def named_capture(self, name):
        next = clone(self)
        new_frame = create_stack_frame(t['named_capture'](name))
        next.tracked_named_group(name)
        next.state['stack'].append(new_frame)
        next.state['total_capture_groups'] += 1
        return next

    def quantifier_element(self, type_fn):
        next = clone(self)
        current_frame = next.get_current_frame()
        # if current_frame['quantifier'] is not None:
        #     raise Exception(unable_to_quantify(type_fn, current_frame['quantifier']['type']))
        current_frame['quantifier'] = t[type_fn]
        return next

    def any_char(self):
        return self.match_element(t['any_char'])

    def whitespace_char(self):
        pass

    def non_whitespace_char(self):
        pass

    def digit(self):
        pass

    def non_digit(self):
        pass

    def word(self):
        pass

    def non_word(self):
        pass

    def word_boundary(self):
        pass

    def non_word_boundary(self):
        pass

    def new_line(self):
        pass

    def carriage_return(self):
        pass

    def tab(self):
        pass

    def null_byte(self):
        pass

    def named_back_reference(self, name):
        assertion(name in self.state['named_groups'], named_group_does_not_exist(name))
        return self.match_element(t['named_back_reference'](name))

    def back_reference(self, index: int):
        assertion(type(index) is int, 'Index must be an integer.')
        assertion(
            index > 0 and index <= self.state['total_capture_groups'],
            invalid_total_capture_groups_index(index, self.state['total_capture_groups']),
        )
        return self.match_element(t['back_reference'](index))

    def any_of(self):
        pass

    def group(self):
        pass

    def assert_ahead(self):
        pass

    def assert_not_ahead(self):
        pass

    def assert_behind(self):
        pass

    def assert_not_behind(self):
        pass

    def optional(self):
        return self.quantifier_element('optional')

    def zero_or_more(self):
        pass

    def zero_or_more_lazy(self):
        pass

    def one_or_more(self):
        pass

    def one_or_more_lazy(self):
        pass

    def exactly(self, count):
        assertion(type(count) is int and count > 0, must_be_positive_integer('count'))
        current_frame = self.get_current_frame()
        # if current_frame['quantifier'] is not None:
        #     raise Exception(unable_to_quantify("exactly", current_frame['quantifier']['type']))
        current_frame['quantifier'] = t['exactly'](count)
        return self

    def at_least(self, count):
        pass

    def between(self, x, y):
        pass

    def between_lazy(self, x, y):
        pass

    def start_of_input(self):
        assertion(self.state['has_defined_start'] is False, start_input_already_defined())
        assertion(self.state['has_defined_end'] is False, cannot_define_start_after_end())
        next = clone(self)
        next.state['has_defined_start'] = True
        next.get_current_element_array().append(t['start_of_input'])
        return next

    def end_of_input(self):
        assertion(self.state['has_defined_end'] is False, end_input_already_defined())
        next = clone(self)
        next.state['has_defined_end'] = True
        next.get_current_element_array().append(t['end_of_input'])
        return next

    def any_of_chars(self, chars):
        pass

    def end(self):
        assertion(len(self.state['stack']) > 1, can_not_end_while_building_root_exp())
        next = clone(self)
        old_frame = next.state['stack'].pop()
        current_frame = next.get_current_frame()
        current_frame['elements'].append(next.apply_quantifier(old_frame['type']['value'](old_frame['elements'])))
        return next

    def anything_but_string(self, string):
        pass

    def anything_but_chars(self, chars):
        pass

    def anything_but_range(self, a, b):
        pass

    def string(self, s):
        assertion(type(s) is str, must_be_a_string('Value', s))
        assertion(len(s) > 0, must_be_one_character('Value'))
        next = clone(self)
        element_value = t['string'](escape_special(s)) if len(s) > 1 else t['char'](escape_special(s))
        current_frame = next.get_current_frame()
        current_frame['elements'].append(next.apply_quantifier(element_value))
        return next

    def char(self, c):
        pass

    def range(self, a, b):
        pass

    def merge_subexpression(self, el, options, parent, increment_capture_groups):
        next_el = clone(el)

        if next_el['type'] == 'back_reference':
            next_el['index'] += parent.state['total_capture_groups']
        if next_el['type'] == 'capture':
            increment_capture_groups()
        if next_el['type'] == 'named_capture':
            group_name = '{}{}'.format(options['namespace'], next_el['name']) if options['namespace'] else next_el['name']
            # parent.tracked_named_group(group_name)
            next_el['name'] = group_name
        if next_el['type'] == 'named_back_reference':
            next_el['name'] = '{}{}'.format(options['namespace'], next_el['name']) if options['namespace'] else next_el['name']
        if 'contains_child' in next_el:
            next_el['value'] = self.merge_subexpression(next_el['value'], options, parent, increment_capture_groups)
        elif 'contains_children' in next_el:
            next_el['value'] = list(map(lambda e: self.merge_subexpression(e, options, parent, increment_capture_groups), next_el['value']))
        if next_el['type'] == 'start_of_input':
            if options['ignore_start_and_end']:
                return t['noop']
            assertion(parent.state['has_defined_start'] is False, str(start_input_already_defined()) + " " + str(ignore_se()))
            # assertion(parent.state['has_defined_end'] is False, str(end_input_already_defined()) + " " + str(ignore_se()))
            # parent.state['has_defined_start'] = True
        if next_el['type'] == 'end_of_input':
            if options['ignore_start_and_end']:
                return t['noop']
            assertion(parent.state['has_defined_end'] is False, str(end_input_already_defined()) + str(ignore_se()))
            # parent.state['has_defined_end'] = True
        return next_el

    def subexpression(self, expr, opts={}):
        assertion(isinstance(expr, RegexBuilder), must_be_instance("Expression", expr, "RegexBuilder"))
        assertion(len(expr.state['stack']) == 1, can_not_call_se(expr.get_current_frame()['type']['type']))
        options = apply_subexpression_defaults(opts)
        expr_next = clone(expr)
        next = clone(self)
        additional_capture_groups = 0
        expr_frame = expr_next.get_current_frame()

        def increment_capture_groups():
            nonlocal additional_capture_groups
            additional_capture_groups += 1

        expr_frame['elements'] = list(
            map(lambda e: self.merge_subexpression(e, options, expr_next, increment_capture_groups), expr_frame['elements'])
        )
        next.state['total_capture_groups'] += additional_capture_groups
        if not options['ignore_flags']:
            for flag_name, enabled in expr_next.state['flags'].items():
                next.state['flags'][flag_name] = enabled or next.state['flags'][flag_name]
        current_frame = next.get_current_frame()
        current_frame['elements'].append(next.apply_quantifier(t['subexpression'](expr_frame['elements'])))
        return next

    def evaluate(self, el):
        pass

    def get_regex_patterns_and_flags(self):
        pass

    def to_regex_string(self):
        pass

    def to_regex(self):
        pass
