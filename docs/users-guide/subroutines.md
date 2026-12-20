---
title: "Subroutines"
description: "This section describes how to extend the dbPager language by defining your own tags and functions, and how to create libraries of user-defined functions."
---

> This section describes how to extend the dbPager language by defining your own tags and functions, and how to create libraries of user-defined functions.

## User-defined tags {#tags}

Just as the C or Pascal language, in addition to built-in functions, allows the programmer to define their own functions, the dbPager language allows you to define user tags. To define a user tag, the `<dbp:tag>` tag is used with the `name` parameter, which defines the tag's name:

```
<dbp:tag name="имя">
[Программный код тега пользователя]
</dbp:tag>
```

The tag must contain dbPager program code to be executed when it is called. All the tag's parameters are converted into the corresponding variables.

### Calling a user tag

To call a user tag, tag names should be defined in the reserved user namespace, `http://dbpager.org.ru/shemas/dbp/3.0/custom`, like this:

```
<имя_тега xmlns="http://dbpager.org.ru/shemas/dbp/3.0/custom">
[Программный код]
</имя_тега>
   
```

In practice it is more convenient to define some name, for example `usr`, for the user namespace in the `module` tag and use user tags with the usr prefix, without specifying the namespace with xmlns every time, as shown in the following example:

!!! example "The for loop"
    This example demonstrates defining a `for` tag, which is absent from the dbPager language because it would be redundant, in order to create a loop. The tag takes the parameters `var`, `from`, `to`, and `step`, which hold the name of the loop-counter variable, the counter's initial value, the counter's final value, and the increment step, respectively. When the tag runs, the step is added to the counter until the counter's value exceeds the given final value, and on each iteration the nested tags are executed.
    To organize a loop using the user-defined for tag, it is called from the user tag namespace defined in `<dbp:module>` as `usr`.
    Input:
    ```
    <?xml version="1.0" encoding="ISO-8859-1" ?>

    <!DOCTYPE dbp:module SYSTEM "http://dbpager.org.ru/shemas/dbp/3.0/module.dtd">

    <dbp:module version="1.0"
       xmlns:dbp="http://dbpager.org.ru/shemas/dbp/3.0"
       xmlns:usr="http://dbpager.org.ru/shemas/dbp/3.0/custom"
       xmlns="http://www.w3.org/1999/xhtml">

    <dbp:tag name="for">
       <dbp:var name="{$var}" value="{$from}">
          <dbp:while test="{$to >= ${$var}}">
             <dbp:execute/>
             <dbp:set name="{$var}" value="{${$var} + $step}"/>
          </dbp:while>
       </dbp:var>
    </dbp:tag>

    <usr:for var="count" from="1" to="5" step="1">
       <p>Line #{$count}</p>
    </usr:for>

    </dbp:module>

    ```
    Output:
    ```
    <p>Line #1</p>
    <p>Line #2</p>
    <p>Line #3</p>
    <p>Line #4</p>
    <p>Line #5</p>

    ```

## User-defined functions {#functions}

Just as the C or Pascal language, in addition to built-in functions, allows you to define user functions, the dbPager language allows you to define user tags.

## User function library {#library}

User tags and user functions are conveniently placed in libraries.

```
<dbp:import href="URL">
```
