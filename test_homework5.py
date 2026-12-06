from byu_pytest_utils import with_import, tier
from unittest.mock import Mock, patch
from inspect import getdoc, getmodule
from doctest import DocTestParser, DocTestRunner
import warnings

core = tier('Core', 1)
advanced = tier('Advanced', 2)
excellent = tier('Excellent', 3)


EXPECTED_COURSE_FORBIDDEN = ['/Projects/project04/assets/page5.html']


def get_course_request_guard(RequestGuard):
    return RequestGuard('https://cs111.byu.edu')


def get_subpath_request_guard(RequestGuard):
    return RequestGuard('https://cs111.byu.edu/Homework/homework07/')


def build_guard(RequestGuard, forbidden, domain='cs111.byu.edu', scheme='https'):
    guard = RequestGuard.__new__(RequestGuard)
    guard.domain = domain
    guard.scheme = scheme
    guard.forbidden = list(forbidden)
    return guard


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_constructor_sets_domain_and_scheme(RequestGuard):
    course_guard = get_course_request_guard(RequestGuard)
    subpath_guard = get_subpath_request_guard(RequestGuard)

    assert course_guard.domain == 'cs111.byu.edu'
    assert course_guard.scheme == 'https'
    assert subpath_guard.domain == 'cs111.byu.edu'
    assert subpath_guard.scheme == 'https'


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_reads_expected_robots_file(RequestGuard):
    course_guard = get_course_request_guard(RequestGuard)
    subpath_guard = get_subpath_request_guard(RequestGuard)

    assert course_guard.forbidden == EXPECTED_COURSE_FORBIDDEN
    assert subpath_guard.forbidden == EXPECTED_COURSE_FORBIDDEN


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_allows_same_domain_urls_not_in_forbidden(RequestGuard):
    guard = build_guard(
        RequestGuard,
        forbidden=['/data', '/images/jpg', '/Projects/Project4/Project4.md'],
    )

    assert guard.can_follow_link('https://cs111.byu.edu/')
    assert guard.can_follow_link('https://cs111.byu.edu/asdf.html')
    assert guard.can_follow_link('https://cs111.byu.edu/Projects/Project4/')
    assert guard.can_follow_link('https://cs111.byu.edu/Projects/Project4/Project3.md')
    assert guard.can_follow_link('https://cs111.byu.edu/images/asdf.jpg')
    assert guard.can_follow_link('https://cs111.byu.edu/images/png/asdf.png')


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_blocks_off_domain_urls(RequestGuard):
    guard = build_guard(RequestGuard, forbidden=[])

    assert not guard.can_follow_link('https://byu.edu/')
    assert not guard.can_follow_link('https://www.cs111.byu.edu/')
    assert not guard.can_follow_link('https://www.wikipedia.org/')


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_blocks_forbidden_prefixes_at_domain_root(RequestGuard):
    guard = build_guard(
        RequestGuard,
        forbidden=['/data', '/images/jpg', '/Projects/Project4/Project4.md'],
    )

    assert not guard.can_follow_link('https://cs111.byu.edu/data/')
    assert not guard.can_follow_link('https://cs111.byu.edu/data/asdf.csv')
    assert not guard.can_follow_link('https://cs111.byu.edu/images/jpg/')
    assert not guard.can_follow_link('https://cs111.byu.edu/images/jpg/asdf.jpg')
    assert not guard.can_follow_link('https://cs111.byu.edu/Projects/Project4/Project4.md')


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_does_not_block_later_path_segments(RequestGuard):
    guard = build_guard(
        RequestGuard,
        forbidden=['/data', '/images/jpg', '/lectures/Stephens'],
    )

    assert guard.can_follow_link('https://cs111.byu.edu/Projects/project04/assets/data/page1.html')
    assert guard.can_follow_link('https://cs111.byu.edu/images/png/asdf.png')
    assert guard.can_follow_link('https://cs111.byu.edu/lectures/Reynolds/')


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_blocks_query_strings_when_path_is_forbidden(RequestGuard):
    guard = build_guard(RequestGuard, forbidden=['/data'])
    assert not guard.can_follow_link('https://cs111.byu.edu/data?download=1')


@core
@with_import('RequestGuard', 'RequestGuard')
def test_CORE_request_guard_live_site_blocks_page5_and_allows_page1(RequestGuard):
    course_guard = get_course_request_guard(RequestGuard)
    assert course_guard.can_follow_link('https://cs111.byu.edu/Projects/project04/assets/page1.html')
    assert not course_guard.can_follow_link('https://cs111.byu.edu/Projects/project04/assets/page5.html')



@advanced
@with_import('RequestGuard', 'RequestGuard')
def test_ADVANCED_request_guard_make_get_request_forwards_stream_for_allowed_urls(RequestGuard):
    guard = build_guard(RequestGuard, forbidden=['/data'])
    allowed_url = 'https://cs111.byu.edu/Projects/project04/assets/page1.html'

    with patch('requests.get') as mock_get:
        mock_response = Mock(status_code=200)
        mock_get.return_value = mock_response
        assert guard.make_get_request(allowed_url, stream=True) is mock_response
        mock_get.assert_called_once_with(allowed_url, stream=True)


@advanced
@with_import('RequestGuard', 'RequestGuard')
def test_ADVANCED_request_guard_make_get_request_skips_blocked_and_off_domain_urls(RequestGuard):
    guard = build_guard(RequestGuard, forbidden=['/data'])

    with patch('requests.get') as mock_get:
        assert guard.make_get_request('https://cs111.byu.edu/data/file.csv', stream=True) is None
        assert guard.make_get_request('https://byu.edu/', stream=True) is None
        mock_get.assert_not_called()


@advanced
@with_import('RequestGuard', 'RequestGuard')
def test_ADVANCED_request_guard_make_get_request_live_site_behaviors(RequestGuard):
    guard = get_course_request_guard(RequestGuard)
    assert guard.forbidden == EXPECTED_COURSE_FORBIDDEN

    for i in range(1, 5):
        response = guard.make_get_request(f'https://cs111.byu.edu/Projects/project04/assets/page{i}.html')
        assert response is not None
        assert response.status_code == 200

    streamed_response = guard.make_get_request(
        'https://cs111.byu.edu/Projects/project04/assets/page1.html',
        stream=True,
    )
    assert streamed_response is not None
    assert streamed_response.status_code == 200
    assert guard.make_get_request('https://cs111.byu.edu/Projects/project04/assets/page5.html') is None
    assert guard.make_get_request('https://byu.edu/', stream=True) is None


def class_docstring_doctest_test(cls):
    owner = getattr(cls, '__module__', None) or getattr(cls, '__name__', None)
    module = getmodule(cls) or cls
    class_scope = {
        **getattr(module, '__dict__', {}),
        cls.__name__: cls,
        **{
        name: getattr(cls, name)
        for name in dir(cls)
        if callable(getattr(cls, name))
        and getattr(getattr(cls, name), '__module__', None) == owner
        and not name.startswith('__')
        and name != 'main'
        },
    }
    for func in dir(cls):
        attr = getattr(cls, func)
        if callable(attr) and getattr(attr, '__module__', None) == owner:
            if func.startswith('__') or func == 'main':
                continue
            doc = getdoc(getattr(cls, func))
            assert doc is not None, f"{func}() is missing a docstring"
            tests = DocTestParser().get_doctest(doc, class_scope, func, None, None)
            if len(tests.examples) == 0:
                warnings.warn(f"{func}() is missing doctest examples, make sure that if applicable you add them to the docstring."
                              + " Note that if you can't think of a way to write a doctest for a function, it's probably fine"
                              + " to leave it alone. This is especially true for functions that involve file operations. See the"
                              + " Code Quality Guidelines or ask your TA for more information.", UserWarning)
                continue
            runner = DocTestRunner()
            runner.run(tests)
            results = runner.summarize()
            assert results.failed == 0, f"{func}() has {results.failed} failing doctest examples"


@excellent
@with_import('RequestGuard', 'RequestGuard')
def test_EXCELLENT_request_guard_docstrings(RequestGuard):
    class_docstring_doctest_test(RequestGuard)
