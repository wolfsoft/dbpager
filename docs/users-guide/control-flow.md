---
title: "Control flow"
description: "This chapter covers the operations that change the order in which the program executes, thereby implementing its logic. They are the equivalents of the switch statement and the pre-condition loop found in imperative programming languages, as well as the conditional statement and counter loop derived from them."
---

> This chapter covers the operations that change the order in which the program executes, thereby implementing its logic. They are the equivalents of the switch statement and the pre-condition loop found in imperative programming languages, as well as the conditional statement and counter loop derived from them.

## Conditional execution {#switch}

During normal execution, all tags run one after another in sequence. To skip a section of code depending on a certain condition, the `switch` and `case` tags are used:

```
<dbp:switch test="выражение">
    <dbp:case match="выражение1">...</dbp:case>
    <dbp:case match="выражение2">...</dbp:case>
    ...
    <dbp:case match="выражениеN">...</dbp:case>
</dbp:switch>
```

## Recursive execution {#while}

The dbPager language has no dedicated syntactic construct for repeating execution under a condition — loop execution is organized using [recursion](http://en.wikipedia.org/wiki/Recursion).

## Derived operations {#analogs}

Using the switch/case and while tags, you can implement the other operations found in imperative programming languages, such as the conditional statement (if) and the counter loop (for). The dbPager standard library provides these operations in the `operators.dbpx` module. Their implementation is trivial:

```
<dbp:tag name="if">
    <dbp:switch test="{$test}">
        <dbp:case match="1">
            <dbp:execute/>
        </dbp:case>
    </dbp:switch>
</dbp:tag>
```

```
<tag name="for">
    <var name="count" value="{$from}">
        <while test="{$to >= $count}">
            <execute/>
            <set name="count" value="{$count + $step}"/>
        </while>
    </var>
</tag>
```
