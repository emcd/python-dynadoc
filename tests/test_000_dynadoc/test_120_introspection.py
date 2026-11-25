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


''' Assert correct function of introspection machinery. '''

# ruff: noqa: E712


import inspect
import types

from .__ import PACKAGE_NAME, cache_import_module


def test_100_introspect_non_documentable( ):
    ''' introspect returns empty sequence for non-documentable objects. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Create minimal context and introspection control
    context = context_module.Context(
        notifier = lambda level, msg: None,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Test with various non-documentable objects
    non_documentable_objects = [
        "string",
        42,
        3.14,
        [ ],
        { },
        lambda x: x,  # lambda function (excluded by name)
        object( ),
    ]
    for obj in non_documentable_objects:
        result = introspection_module.introspect(
            obj, context, introspection_control, cache, table
        )
        assert result == ( ), (
            f"Expected empty sequence for {type( obj ).__name__}, "
            f"got {result}" )


def test_101_introspect_function_with_no_annotations( ):
    ''' introspect handles functions with no annotations gracefully. '''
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
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Create a function with no annotations
    def unannotated_function( x, y ):
        ''' Function without any type annotations. '''
        return x + y
    result = introspection_module.introspect(
        unannotated_function, context, introspection_control, cache, table
    )
    # Should return empty sequence since no annotations to process
    assert result == ( )


def test_102_introspect_function_with_signature_error( ):
    ''' introspect handles functions that raise ValueError during signature
        inspection. '''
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
    introspection_control = context_module.IntrospectionControl( )
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Create a function that will cause signature inspection to fail
    # We'll mock this by creating a function with problematic attributes
    def problematic_function( ):
        pass
    # Add type annotations to make it worth introspecting
    problematic_function.__annotations__ = { 'return': int }
    # Patch the signature method to raise ValueError
    original_signature = inspect.signature
    def mock_signature( func, **kwargs ):
        if func is problematic_function:
            raise ValueError( "Mock signature error" )
        return original_signature( func, **kwargs )
    # Monkey patch for this test
    inspect.signature = mock_signature
    try:
        result = introspection_module.introspect(
            problematic_function, context, introspection_control, cache, table
        )
        # Should return empty sequence due to signature error
        assert result == ( )
        # Should have captured an error message
        assert len( errors_captured ) == 1
        assert "Could not assess signature" in errors_captured[ 0 ]
        assert "Mock signature error" in errors_captured[ 0 ]
    finally:
        # Restore original signature function
        inspect.signature = original_signature


def test_103_introspect_function_empty_parameters( ):
    ''' _introspect_function handles functions with empty parameters. '''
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
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Create a function with return annotation but no parameters
    def no_params_function( ) -> int:
        ''' Function with no parameters but return annotation. '''
        return 42
    # Add return annotation
    no_params_function.__annotations__ = { 'return': int }
    result = introspection_module._introspect_function(
        no_params_function, context, cache, table
    )
    # Should return information about the return value only
    assert len( result ) == 1
    assert isinstance( result[ 0 ], interfaces_module.ReturnInformation )
    assert result[ 0 ].annotation is int


def test_104_introspect_function_missing_return_annotation( ):
    ''' _introspect_function handles functions without return annotations. '''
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
    cache = interfaces_module.AnnotationsCache( )
    table = { }
    # Create a function with parameter annotations but no return annotation
    def no_return_function( x: int ) -> None:
        ''' Function with parameters but no return annotation in
            __annotations__. '''
        pass
    # Manually set annotations without 'return' key
    no_return_function.__annotations__ = { 'x': int }
    result = introspection_module._introspect_function(
        no_return_function, context, cache, table
    )
    # Should return information about parameters only, no return info
    assert len( result ) == 1
    assert isinstance( result[ 0 ], interfaces_module.ArgumentInformation )
    assert result[ 0 ].name == 'x'


def test_200_is_attribute_visible_with_module_all( ):
    ''' is_attribute_visible respects module __all__ when present. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    # Create a mock module with __all__ defined
    mock_module = types.ModuleType( 'mock_module' )
    mock_module.__all__ = [ 'public_attr', 'also_public' ]
    # Test attributes in __all__
    assert introspection_module.is_attribute_visible(
        mock_module, 'public_attr', str, None
    ) == True
    assert introspection_module.is_attribute_visible(
        mock_module, 'also_public', int, None
    ) == True
    # Test attributes not in __all__ (should be hidden even if public-looking)
    assert introspection_module.is_attribute_visible(
        mock_module, 'not_in_all', str, None
    ) == False
    assert introspection_module.is_attribute_visible(
        mock_module, 'another_attr', str, "Has description"
    ) == False  # Even with description, not in __all__


def test_201_is_attribute_visible_without_module_all( ):
    ''' is_attribute_visible uses default logic when module has no __all__. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    # Create a mock module without __all__
    mock_module = types.ModuleType( 'mock_module_no_all' )
    # Explicitly ensure no __all__ attribute
    assert not hasattr( mock_module, '__all__' )
    # Test public names with descriptions
    assert introspection_module.is_attribute_visible(
        mock_module, 'public_attr', str, "Has description"
    ) == True
    # Test public names without descriptions (still visible due to public name)
    assert introspection_module.is_attribute_visible(
        mock_module, 'public_attr', str, None
    ) == True
    # Test private names with descriptions (visible due to description)
    assert introspection_module.is_attribute_visible(
        mock_module, '_private_attr', str, "Has description"
    ) == True
    # Test private names without descriptions (hidden)
    assert introspection_module.is_attribute_visible(
        mock_module, '_private_attr', str, None
    ) == False


def test_300_reduce_annotation_cycle_detection( ):
    ''' reduce_annotation detects and breaks circular references. '''
    introspection_module = cache_import_module(
        f"{PACKAGE_NAME}.introspection" )
    context_module = cache_import_module( f"{PACKAGE_NAME}.context" )
    interfaces_module = cache_import_module( f"{PACKAGE_NAME}.interfaces" )
    # Create context with warning capture
    warnings_captured = [ ]
    def capture_notifier( level, message ):
        warnings_captured.append( ( level, message ) )
    context = context_module.Context(
        notifier = capture_notifier,
        fragment_rectifier = lambda fragment, source: fragment,
        visibility_decider = (
            lambda possessor, name, annotation, description: True )
    )
    adjuncts = interfaces_module.AdjunctsData( )
    cache = interfaces_module.AnnotationsCache( )
    # Create a circular reference by manually manipulating the cache
    # This simulates what would happen with truly circular type annotations
    circular_annotation = "SelfReferential"
    # First, mark it as incomplete (this is what happens during processing)
    cache.enter( circular_annotation )  # Marks as incomplete
    # Now try to reduce it again - this should detect the cycle
    result = introspection_module.reduce_annotation(
        circular_annotation, context, adjuncts, cache
    )
    # Should return Any and issue a warning
    typing_module = cache_import_module( f"{PACKAGE_NAME}.__" )
    assert result is typing_module.typx.Any
    # Should have captured a cycle detection warning
    assert len( warnings_captured ) == 1
    level, message = warnings_captured[ 0 ]
    assert level == 'admonition'
    assert 'circular reference' in message.lower( )
    assert 'SelfReferential' in message


def test_301_reduce_annotation_normal_caching( ):
    ''' reduce_annotation caches results normally for non-circular cases. '''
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
    # Test with a simple annotation
    simple_annotation = int
    # First reduction
    result1 = introspection_module.reduce_annotation(
        simple_annotation, context, adjuncts, cache
    )
    # Second reduction should hit cache
    result2 = introspection_module.reduce_annotation(
        simple_annotation, context, adjuncts, cache
    )
    # Results should be identical and cached
    assert result1 is result2
    assert result1 is int
    # Verify it's actually in the cache
    cached_result = cache.access( simple_annotation )
    assert cached_result is int
