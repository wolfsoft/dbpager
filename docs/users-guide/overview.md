---
title: "Language overview"
description: "This chapter covers an overview of the dbPager programming language: the reasons for its creation, its features compared with other programming languages, and the structure of a dbPager program illustrated by the simplest possible program."
---

> This chapter covers an overview of the dbPager programming language: the reasons for its creation, its features compared with other programming languages, and the structure of a dbPager program illustrated by the simplest possible program.

## Why the dbPager language was created {#header}

The dbPager language appeared as a result of the need to solve, within tight deadlines, tasks of dynamically generating HTML pages for interactive web sites. These tasks required a rapid-development tool for typical site templates that could be mastered even by a web designer who knows markup languages but not programming languages. Such simplicity would make it possible to divide the work of the web designer and the programmer effectively on a single project. In addition, this tool had to have the ability to be extended by the programmer when necessary.

To meet these requirements, the common, widely accepted ways of solving such tasks were considered. All the numerous available tools could be divided into categories by the principle they use to generate dynamic pages:

- Static HTML pages contain inserts of program code that generate the dynamic part of the page. Examples of this approach are such languages as PHP and ASP.
- Program code fully dynamically generates the content of the HTML page using output operations. A striking example of this approach is the Perl and Python languages.
- The DBMS contains all the logic necessary to generate the web page, based on its own facilities (for example, stored procedures). A web server that supports translating HTTP requests to the DBMS presents the results of its execution as dynamically generated data in XML format, which then undergoes transformation into an HTML page using XSL transformations. An example of this approach is the integration of MS SQL Server and Microsoft IIS.

The proposed ways of solving these tasks have their advantages and disadvantages. The first approach does not allow separating the work of the programmer and the web designer, forcing the web designer to learn programming. The second approach also does not allow the web designer and programmer to divide their responsibilities and forces the programmer to do web design. The third approach also involves engaging a DBMS programmer, is poorly extensible, and is fairly functionally limited. As a result, there is a large segment of solutions to specific application tasks ([web application framework](http://en.wikipedia.org/wiki/Web_application_framework)) that, however, lack the necessary universality and are often difficult to master.

The [XSL transformation](http://ru.wikipedia.org/wiki/XSLT) technology is mostly free of these drawbacks, allowing information to be separated from its representation. By pre-agreeing the XML data-transfer format between the programmer and the web designer, work proceeds in parallel on the web design in the form of XSL transformation files and on the system's program core, which generates the XML representation of the data. The problem was that no such universal core existed, which is why the dbPager Server application server and the language describing the logic of the application running in its environment appeared. The language has undergone many changes and is currently a full-fledged programming language for solving a wide range of tasks of efficient dynamic generation of XML, JSON, or HTML code, combining simplicity with broad capabilities.

## Language features {#features}

The dbPager language is a multiparadigm programming language in which both the imperative style of programming and the declarative and functional styles can be combined. The language syntax is based on [XML](http://www.w3.org/TR/1998/REC-xml-19980210) and somewhat resembles the syntax of the [XSL](http://www.w3.org/TR/xsl) and [JSTL](http://ru.wikipedia.org/wiki/JSTL) languages, but nothing more. As in these languages, a dbPager program is a conforming XML document whose correctness can be checked using widely used tools for verifying that an XML document conforms to its schema, even before the program runs.

The basic syntactic element of a dbPager program is the `тег` (tag). The concept of a tag is identical to the concept of an element in XML. In terms of functionality it corresponds to functions in other programming languages. Like a function, a tag takes as parameters arguments corresponding to attributes in XML. In addition, a tag can contain nested tags and text. A tag is the unit of program execution; depending on its purpose, executing a tag leads to the corresponding results.

![language-tag.png](../assets/language-tag.png)

(1 — tag name; 2, 3 — parameters; 4 — end of tag; 5 — tag content)

A dbPager program is a hierarchical structure consisting of tags nested inside one another. Visually, a program can be represented as a tree:

![program-diagram.png](../assets/program-diagram.png)

### Program execution

The program executes as follows. Tags are executed sequentially, one after another. When a tag executes, first all the tags nested in it execute, and only then does the next tag execute. In the figure, the numbers indicate its execution order.

Each tag, in addition to its own parameters, has an input stream and an output data stream. A tag can contain nested text, which enters the input data stream. In addition, a tag can itself generate some data. As a result of the tag's execution, this data, after processing, is passed to the tag's output stream. Each tag's output data stream is the input data stream of the parent tag, so a tag can also manipulate the results of the execution of the tags nested in it. The result of the program as a whole is the content of the root tag's output stream.

In the program example shown above, two tags (3 and 4) contain nested text (`z = {$z}`); the other tags contain no nested text. During execution, tags 1, 2, 3, and 4 execute in sequence. Tag (3) places the string `z = 6` in its output stream, and tag (4) places the string `z = 9`. These strings enter the input data stream of their parent tag (2), which in turn places the received string `z = 6z = 9` in its output stream. Next the string enters the input stream of tag (1). This tag is the root, and as a result this string becomes the result of the program's execution.

### Namespaces

To associate tags with the function they perform and to avoid the problem of tag-name collisions, the [XML namespace](http://www.w3.org/TR/REC-xml-names) mechanism is used. The system core tags, as well as the tags of external modules, are registered in the corresponding namespaces, characterized by unique [URI](http://www.ietf.org/rfc/rfc2396.txt) addresses:

| Module | URI | Description |
|---|---|---|
| core | http://dbpager.org.ru/schemas/dbp/3.0 | dbPager Server system tags |
| core | http://dbpager.org.ru/schemas/dbp/3.0/custom | User-defined tags |
| dbp_bdb | http://dbpager.org.ru/schemas/dbp/3.0/bdb | Berkeley DB data store support tags |
| dbp_odbc | http://dbpager.org.ru/schemas/dbp/3.0/odbc | Tags for working with databases via the ODBC interface |

Other external modules may use different URIs — consult their documentation.

Tags that do not belong to any of the registered namespaces are processed in a special way — as ordinary text, but within the general execution order common to all tags.

The program example given above shows how to unambiguously define a namespace for the program's tags: the string `xmlns:dbp="http://dbpager.org.ru/schemas/dbp/3.0"` assigns the alias name `dbp` to the namespace `http://dbpager.org.ru/schemas/dbp/3.0`. Thus, the tag `dbp:var` is unambiguously defined as a system core function. As a result of using different namespaces, tags with the same name but carrying different functions can exist simultaneously.

!!! tip "Tip"
    It is convenient to define all the namespaces used at once in the root module tag — this improves the readability of the program text.

### Comments

A dbPager program can contain comments. Comments are blocks of text that carry informational value for the developer and are not interpreted in any way. Besides their purely reference function for the program code, comments are convenient to use when debugging the program, to temporarily exclude some block of code.

A comment begins with the character sequence `<!--` and ends with the character sequence `-->`. Nested comments are not allowed:

```
<?xml version="1.0" encoding="utf-8"?>

<!--
    Это комментарий.
    Он игнорируется при выполнении программы.
-->

<dbp:module
    xmlns:dbp="http://dbpager.org.ru/schemas/dbp/3.0"
    xmlns:usr="http://dbpager.org.ru/schemas/dbp/3.0/custom"
>

<!-- Здесь будет расположен код программы -->

</dbp:module>
```

## A dbPager program {#byexample}

Let us consider an example of a simple program that generates the lyrics of the song "[99 bottles of beer on the wall](http://99-bottles-of-beer.net)":

```
<?xml version="1.0" encoding="utf-8"?>

<dbp:module
    xmlns:dbp="http://dbpager.org.ru/schemas/dbp/3.0"
    xmlns:usr="http://dbpager.org.ru/schemas/dbp/3.0/custom"
>

<dbp:tag name="sing">
    {$number} bottles of beer on the wall, {$number} bottles of beer.{$crlf}
    Take one down, pass it around, {$number - 1} bottles of beer on the wall.{$crlf}{$crlf}
    <dbp:switch test="{($number - 1) = 0}">
        <dbp:case match="1">
            Go to the store and buy some more,{$crlf}
            99 bottles of beer on the wall.{$crlf}
        </dbp:case>
        <dbp:case match="0">
            <usr:sing number="{$number - 1}"/>
        </dbp:case>
    </dbp:switch>
</dbp:tag>

<dbp:var name="crlf" value="{byte(13)}{byte(10)}">
    <usr:sing number="99"/>
</dbp:var>

</dbp:module>
```

The program text consists, at a minimum, of a header:

```
<?xml version="1.0" encoding="utf-8"?>
```

In the header you can set the character encoding used in the program text (the `encoding` parameter). After the header, exactly one root tag — `module` — must follow, which contains the other tags and/or text that make up the program code. It is convenient to define in the root tag all the namespaces that will be used in the program:

```
<dbp:module
    xmlns:dbp="http://dbpager.org.ru/schemas/dbp/3.0"
    xmlns:usr="http://dbpager.org.ru/schemas/dbp/3.0/custom"
>
[код программы]
</dbp:module>
```

In this case we define the names `dbp` and `usr` for the namespaces of the core tags and user tags, respectively.

The `dbp:tag` tag, when the program runs, simply declares a user function named `sing` in the `http://dbpager.org.ru/schemas/dbp/3.0/custom` namespace; the tags nested in it are not executed. The tag that follows it, `dbp:var`, initializes the variable named `crlf` with the value of a line break (CRLF).

Once the variable is initialized, the user function `usr:sing`, declared earlier, executes. Before this function executes, its parameter `number` is initialized with the value `99`. When the `usr:sing` function executes, all the tags nested in the `dbp:tag name="user"` tag execute. Let us consider what happens.

First, the following text is written to the output stream:

```
99 bottles of beer on the wall, 99 bottles of beer.
Take one down, pass it around, 98 bottles of beer on the wall.
```

When the text is output, the value of the function parameter is substituted and the specified computations are performed.

Next, by means of the `dbp:switch` tag, the value of the parameter decreased by one is compared with zero. If this is so (`dbp:case match="1"`), the following phrase is output:

```
Go to the store and buy some more,
99 bottles of beer on the wall.
```

Otherwise (`dbp:case match="0"`), the `usr:sing` function is called recursively with the value of the `number` parameter decreased by one.

Thus the looped execution of the `usr:sing` function is implemented; the song text about beer is output 99 times, and on the hundredth call of the function the final verse of the song is output and program execution stops.
