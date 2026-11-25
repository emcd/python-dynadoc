# vim: set filetype=python fileencoding=utf-8:
# -*- coding: utf-8 -*-

#============================================================================#
#                                                                            #
#  Licensed under the Apache License, Version 2.0 (the "License");           #
#  you may not use this file except in compliance with the License.          #
#  You may obtain a copy of the License at                                   #
#                                                                            #
#      http://www.apache.org/licenses/LICENSE-2.0                            #
#                                                                            #
#  Unless required by applicable law or agreed to in writing, software       #
#  distributed under the License is distributed on an "AS IS" BASIS,         #
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  #
#  See the License for the specific language governing permissions and       #
#  limitations under the License.                                            #
#                                                                            #
#============================================================================#


''' Assert correct function of annotation access and resolution. '''



import sys
import types

import pytest

from .__ import PACKAGE_NAME, cache_import_module
def test_500_access_annotations_exception_handler( ):
    ''' _access_annotations handles TypeError gracefully. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    # Capture error notifications
    errors_captured = [ ]
    def capture_notifier( level, message ):
        if level == 'error':
            errors_captured.append( message )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    # Create an object that will cause get_annotations to fail
    problematic_object = types.ModuleType( 'test_module' )
    # Patch get_annotations to raise TypeError
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    original_get_annotations = typing_module.typx.get_annotations
    def mock_get_annotations( obj, **kwargs ):
        if obj is problematic_object:
            raise TypeError( "Mock annotation access error" )
        return original_get_annotations( obj, **kwargs )
    typing_module.typx.get_annotations = mock_get_annotations
    try:
        # This should be a private function, so we need to access it
        result = introspection_module._access_annotations(
            problematic_object, context
        )
        # Should return empty mapping due to exception
        assert len( result ) == 0
        # Should have captured an error message
        assert len( errors_captured ) == 1
        assert "Cannot access annotations" in errors_captured[ 0 ]
        assert "Mock annotation access error" in errors_captured[ 0 ]
    finally:
        # Restore original function
        typing_module.typx.get_annotations = original_get_annotations


def test_501_filter_reconstitute_annotation_exception_handler( ):
    ''' _filter_reconstitute_annotation handles TypeError gracefully. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Capture error notifications
    errors_captured = [ ]
    def capture_notifier( level, message ):
        if level == 'error':
            errors_captured.append( message )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    adjuncts = interfaces_module.AdjunctsData( )
    cache = interfaces_module.AnnotationsCache( )
    # Create a mock origin that will fail reconstruction

    class ProblematicOrigin:
        __name__ = "ProblematicType"
        def __getitem__( self, args ):
            raise TypeError( "Cannot reconstruct with these arguments" )

    origin = ProblematicOrigin( )
    # Arguments that will cause reconstruction to fail
    arguments = ( int, str )
    # Call the private function
    result = introspection_module._filter_reconstitute_annotation(
        origin, arguments, context, adjuncts, cache
    )
    # Should return the original origin due to exception
    assert result is origin
    # Should have captured an error message
    assert len( errors_captured ) == 1
    assert "Cannot reconstruct" in errors_captured[ 0 ]
    assert "ProblematicType" in errors_captured[ 0 ]


def test_502_reduce_annotation_core_no_arguments( ):
    ''' _reduce_annotation_core handles types with no arguments. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    adjuncts = interfaces_module.AdjunctsData( )
    cache = interfaces_module.AnnotationsCache( )
    # Create a mock generic type with no arguments

    class MockGeneric:
        pass

    # Mock get_origin and get_args to simulate a generic with no arguments
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    original_get_origin = typing_module.typx.get_origin
    original_get_args = typing_module.typx.get_args
    def mock_get_origin( annotation ):
        if annotation is MockGeneric:
            return object  # Some non-None origin
        return original_get_origin( annotation )
    def mock_get_args( annotation ):
        if annotation is MockGeneric:
            return ( )  # Empty arguments tuple
        return original_get_args( annotation )
    typing_module.typx.get_origin = mock_get_origin
    typing_module.typx.get_args = mock_get_args
    try:
        result = introspection_module._reduce_annotation_core(
            MockGeneric, context, adjuncts, cache
        )
        # Should return the annotation unchanged when no arguments
        assert result is MockGeneric
    finally:
        # Restore original functions
        typing_module.typx.get_origin = original_get_origin
        typing_module.typx.get_args = original_get_args


def test_503_introspect_module_scan_attributes( ):
    ''' _introspect_module scans unannotated module attributes when
        enabled. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Use realistic visibility decider (same as default behavior)
    def realistic_visibility_decider(
        possessor, name, annotation, description
    ):
        return bool( description ) or not name.startswith( '_' )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = realistic_visibility_decider
    )
    # Create introspection control with scan_attributes enabled
    introspection_control = context_module.IntrospectionControl(
        module_control = context_module.ModuleIntrospectionControl(
            scan_attributes = True
        )
    )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Create a mock module with mixed attributes
    mock_module = types.ModuleType( 'test_scan_module' )
    mock_module.annotated_attr = "annotated"
    mock_module.unannotated_attr = "unannotated"
    mock_module._private_attr = "private"
    mock_module.some_function = lambda: None
    # Add annotations to the module (only annotated_attr)
    mock_module.__annotations__ = { 'annotated_attr': str }
    # Call _introspect_module with scan_attributes enabled
    result = introspection_module._introspect_module(
        mock_module, context, introspection_control, cache, table
    )
    # Should find both annotated and unannotated attributes
    found_names = [ info.name for info in result ]
    assert 'annotated_attr' in found_names      # From annotations
    assert 'unannotated_attr' in found_names    # From scan_attributes
    assert '_private_attr' not in found_names   # Private, no description
    assert 'some_function' not in found_names   # Callable
    # Should not find built-in module attributes
    builtin_attrs = [
        '__doc__', '__loader__', '__name__', '__package__', '__spec__'
    ]
    for attr in builtin_attrs:
        assert attr not in found_names
    # Check both types of attributes found
    annotated_info = next(
        info for info in result if info.name == 'annotated_attr'
    )
    assert annotated_info.annotation is str
    unannotated_info = next(
        info for info in result if info.name == 'unannotated_attr'
    )
    assert unannotated_info.annotation is interfaces_module.absent
    assert unannotated_info.description is None


def test_504_introspect_class_scan_attributes( ):
    ''' _introspect_class scans unannotated class attributes when enabled. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Use realistic visibility decider
    def realistic_visibility_decider(
        possessor, name, annotation, description
    ):
        return bool( description ) or not name.startswith( '_' )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = realistic_visibility_decider
    )
    # Create introspection control with scan_attributes enabled
    introspection_control = context_module.IntrospectionControl(
        class_control = context_module.ClassIntrospectionControl(
            scan_attributes = True
        )
    )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Create a mock class with mixed attributes

    class MockClass:
        # This will be in __annotations__ and should be skipped in scan
        annotated_attr: str = "annotated"
        # This should be found by scan
        unannotated_attr = "unannotated"
        # This is callable and should be skipped by scan
        def some_method( self ):
            pass
        # This is private and should be filtered out
        _private_attr = "private"

    # Add annotations
    MockClass.__annotations__ = { 'annotated_attr': str }
    MockClass.__module__ = 'test_module'
    MockClass.__qualname__ = 'MockClass'
    # Call _introspect_class with scan_attributes enabled
    result = introspection_module._introspect_class(
        MockClass, context, introspection_control, cache, table
    )
    # Should find both annotated and unannotated attributes, but not callables
    found_names = [ info.name for info in result ]
    assert 'annotated_attr' in found_names      # From annotations
    assert 'unannotated_attr' in found_names    # From scan_attributes
    # Callable, documented separately
    assert 'some_method' not in found_names
    assert '_private_attr' not in found_names   # Private, no description
    # Check both types of attributes found
    annotated_info = next(
        info for info in result if info.name == 'annotated_attr'
    )
    assert annotated_info.annotation is str
    unannotated_info = next(
        info for info in result if info.name == 'unannotated_attr'
    )
    assert unannotated_info.annotation is interfaces_module.absent
    assert unannotated_info.description is None


def test_505_introspect_resolves_forward_ref( ):
    ''' introspect resolves explicit ForwardRef annotations to types. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_int = typing_module.typx.ForwardRef( 'int' )
    forward_str = typing_module.typx.ForwardRef( 'str' )
    def documented_function( value: forward_int ) -> forward_str:
        ''' Function with ForwardRef annotations. '''
        return str( value )
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    assert argument.annotation is int
    return_ = next(
        info for info in result
        if isinstance( info, interfaces_module.ReturnInformation ) )
    assert return_.annotation is str


def test_506_introspect_unresolvable_forward_ref( ):
    ''' introspect documents unresolvable ForwardRef as string. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_missing = typing_module.typx.ForwardRef( 'NoSuchName' )
    def documented_function( value: forward_missing ):
        ''' Function with unresolvable ForwardRef annotation. '''
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    assert argument.annotation == 'NoSuchName'


def test_507_access_annotations_uses_forwardref_format( ):
    ''' _access_annotations requests FORWARDREF format. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    original_get_annotations = typing_module.typx.get_annotations
    formats_captured = [ ]
    def mock_get_annotations( obj, **kwargs ):
        formats_captured.append( kwargs.get( 'format' ) )
        return original_get_annotations( obj, **kwargs )
    typing_module.typx.get_annotations = mock_get_annotations
    try:
        def documented_function( value: int ):
            ''' Function with simple annotation. '''
        result = introspection_module._access_annotations(
            documented_function, context
        )
        assert result[ 'value' ] is int
        assert formats_captured == [ typing_module.typx.Format.FORWARDREF ]
    finally:
        typing_module.typx.get_annotations = original_get_annotations


def test_508_introspect_resolves_forward_ref_with_namespaces( ):
    ''' introspect resolves ForwardRef with resolver namespaces. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolver_globals = { 'Alias': int },
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_alias = typing_module.typx.ForwardRef( 'Alias' )
    def documented_function( value: forward_alias ):
        ''' Function with namespaced ForwardRef annotation. '''
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    assert argument.annotation is int


def test_509_introspect_resolves_nested_forward_ref( ):
    ''' introspect resolves ForwardRef to generic alias. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_nested = typing_module.typx.ForwardRef( 'list[int]' )
    def documented_function( value: forward_nested ):
        ''' Function with nested ForwardRef annotation. '''
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    assert argument.annotation == list[ int ]


def test_510_strict_warns_on_unresolvable_forward_ref( ):
    ''' STRICT mode warns about unresolvable ForwardRef objects. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    # Capture notifications
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Strict,
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_missing = typing_module.typx.ForwardRef( 'NoSuchName' )
    def documented_function( value: forward_missing ):
        ''' Function with unresolvable ForwardRef annotation. '''
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    # Documents unresolved form after warning
    assert argument.annotation == 'NoSuchName'
    assert len( notifications_captured ) == 1
    level, message = notifications_captured[ 0 ]
    assert level == 'admonition'
    assert 'NoSuchName' in message


def test_511_strict_warns_on_string_annotation( ):
    ''' STRICT mode warns about unresolved string annotations. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Capture notifications
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Strict,
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    def documented_function( value ):
        ''' Function with string annotation. '''
    documented_function.__annotations__ = { 'value': 'NoSuchName' }
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    # Documents unresolved form after warning
    assert argument.annotation == 'NoSuchName'
    assert len( notifications_captured ) == 1
    level, message = notifications_captured[ 0 ]
    assert level == 'admonition'
    assert 'NoSuchName' in message


def test_512_accept_silent_on_unresolvable_forward_ref( ):
    ''' ACCEPT mode falls back silently for unresolvable ForwardRef. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    # Capture notifications
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Accept,
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_missing = typing_module.typx.ForwardRef( 'NoSuchName' )
    def documented_function( value: forward_missing ):
        ''' Function with unresolvable ForwardRef annotation. '''
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    assert argument.annotation == 'NoSuchName'
    assert notifications_captured == [ ]


def test_513_accept_resolves_forward_ref( ):
    ''' ACCEPT mode resolves ForwardRef objects when possible. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    # Capture notifications
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Accept,
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    forward_int = typing_module.typx.ForwardRef( 'int' )
    def documented_function( value: forward_int ):
        ''' Function with resolvable ForwardRef annotation. '''
    result = introspection_module.introspect(
        documented_function, context, introspection_control, cache, table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation ) )
    assert argument.annotation is int
    assert notifications_captured == [ ]


@pytest.mark.skipif(
    sys.version_info < ( 3, 14 ),
    reason = 'Lazy annotation evaluation requires Python 3.14.' )
def test_514_introspect_genuinely_deferred_annotations( ):  # pragma: no cover
    ''' introspect documents genuinely deferred annotations. '''
    package = cache_import_module( f"{PACKAGE_NAME}" )
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Bare names stay unevaluated at definition on Python 3.14+.
    def deferred_function(
        missing: Missing, present: int  # noqa: F821
    ) -> list[ Missing ]:  # noqa: F821
        ''' Function with genuinely deferred annotations. '''
    # Public decorator documents without raising.
    decorated = package.with_docstring( )( deferred_function )
    assert 'Missing' in decorated.__doc__
    # STRICT mode warns while documenting the unresolved form.
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    strict = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Strict,
    )
    introspection_control = context_module.IntrospectionControl( )
    table = { }
    result = introspection_module.introspect(
        deferred_function, strict, introspection_control,
        interfaces_module.AnnotationsCache( ), table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'missing' )
    assert argument.annotation == 'Missing'
    assert any(
        level == 'admonition' and 'Missing' in message
        for level, message in notifications_captured )
    # Resolver namespaces resolve genuinely deferred references.
    namespaced = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolver_globals = { 'Missing': int },
    )
    result = introspection_module.introspect(
        deferred_function, namespaced, introspection_control,
        interfaces_module.AnnotationsCache( ), table
    )
    argument = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'missing' )
    assert argument.annotation is int


def test_515_introspect_unresolvable_dotted_forward_ref( ):
    ''' introspect falls back for unresolvable dotted references. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    accept = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Accept,
    )
    introspection_control = context_module.IntrospectionControl( )
    table = { }
    forward_bad = typing_module.typx.ForwardRef( 'int.no_such_attr' )
    def documented_function( bad: forward_bad, good: int ):
        ''' Function with unresolvable and valid annotations. '''
    result = introspection_module.introspect(
        documented_function, accept, introspection_control,
        interfaces_module.AnnotationsCache( ), table
    )
    bad = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'bad' )
    assert bad.annotation == 'int.no_such_attr'
    good = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'good' )
    assert good.annotation is int
    assert notifications_captured == [ ]
    strict = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Strict,
    )
    result = introspection_module.introspect(
        documented_function, strict, introspection_control,
        interfaces_module.AnnotationsCache( ), table
    )
    bad = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'bad' )
    assert bad.annotation == 'int.no_such_attr'
    assert any(
        level == 'admonition' and 'int.no_such_attr' in message
        for level, message in notifications_captured )


@pytest.mark.skipif(
    sys.version_info < ( 3, 14 ),
    reason = 'Lazy ForwardRef construction requires Python 3.14.' )
def test_516_introspect_malformed_forward_ref( ):  # pragma: no cover
    ''' introspect falls back for malformed ForwardRef expressions. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    notifications_captured = [ ]
    def capture_notifier( level, message ):
        notifications_captured.append( ( level, message ) )
    accept = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Accept,
    )
    introspection_control = context_module.IntrospectionControl( )
    table = { }
    forward_bad = typing_module.typx.ForwardRef( 'int[' )
    def documented_function( bad: forward_bad, good: int ):
        ''' Function with malformed and valid annotations. '''
    result = introspection_module.introspect(
        documented_function, accept, introspection_control,
        interfaces_module.AnnotationsCache( ), table
    )
    bad = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'bad' )
    assert bad.annotation == 'int['
    good = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'good' )
    assert good.annotation is int
    assert notifications_captured == [ ]
    strict = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True ),
        resolution_mode = interfaces_module.ResolutionModes.Strict,
    )
    result = introspection_module.introspect(
        documented_function, strict, introspection_control,
        interfaces_module.AnnotationsCache( ), table
    )
    bad = next(
        info for info in result
        if isinstance( info, interfaces_module.ArgumentInformation )
        and info.name == 'bad' )
    assert bad.annotation == 'int['
    assert any(
        level == 'admonition' and 'int[' in message
        for level, message in notifications_captured )
