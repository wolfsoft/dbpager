---
title: "Text operations"
description: "The dbPager language provides convenient facilities for processing text, offering functions for frequently used operations such as search and replace. This chapter covers the functions for working with text."
---

> The dbPager language provides convenient facilities for processing text, offering functions for frequently used operations such as search and replace. This chapter covers the functions for working with text.

## Splitting text into fragments {#split}

The dbPager language provides the `dbp:split` tag for tokenizing text (splitting a string into fragments):

```
<dbp:split [name="имя[,имя,...]"]
	  value="исходная строка"
	  [separator="разделитель"]
	  [order="(asc,desc)"]>
   ...
</dbp:split>
```

The `value` parameter defines the source string to be split into fragments; `separator` defines one or more characters that will serve as the fragment separators, and the `name` parameter takes one or more variable names into which the result will be placed.

If the `name` parameter is not set, the variable name defaults to `result`. If the `separator` parameter is not set, the separator character is a comma.

The `order` parameter defines the output order of the results — ascending or descending. By default the order is ascending.

The dbp:split tag splits the string into fragments using the specified separators, after which, depending on the number of variables given in the `name` parameter:

- If the `value` parameter contains a single variable name, the variable with that name is initialized, after which all the nested tags are executed as many times as there are fragments in the source string. Each time before the nested tags run, the next found fragment of text is assigned to the result variable. Counting the number of words in text. The program splits the text into separate words and counts the total number of words in the text. <dbp:var name="count" value="0"> <dbp:var name="text" value="This is a text to count words within"> <dbp:split value="{$text}" separator=" "> <dbp:set name="count">{$count + 1}</dbp:set> </dbp:split> </dbp:var> The words count: {$count} </dbp:var> The words count: 8
- If the `value` parameter contains several variable names, the source string is broken into no more fragments than there are variables in the `name` parameter. After that, each variable is initialized with the value of the fragment found in turn, and the tags nested inside dbp:split are executed once. Parsing an address into elements. The program splits a set of network addresses, given as "address:port[;address:port;...]", into separate elements. <dbp:var name="addrs" value="127.0.0.1:80;192.168.0.1:8080"> <dbp:split value="{$addrs}" separator=";"> <dbp:split name="host,port" separator=":" value="{$result}"> host: {$host}\n port: {$port}\n </dbp:split> </dbp:split> </dbp:var> host: 127.0.0.1 port: 80 host: 192.168.0.1 port: 8080

## Finding and replacing a substring {#substr}

To find one string and replace it with another in a given text, the `dbp:substr` tag is used:

```
<dbp:substr [name="имя"] what="строка для поиска" with="строка для замены" value="исходная строка">
   ...
</dbp:substr>
```

## Regular expressions {#regexp}

If you need to find and replace a substring in text according to more complex criteria than simple comparison, you can use [regular expressions](http://en.wikipedia.org/wiki/Regular_expression). The `regexp` tag provides the ability to use Perl-compatible regular expressions to find and replace a substring in text:

```
<dbp:regexp [name="имя переменной"] expr="регулярное выражение" value="исходная строка"
            [with="строка замены"]>
   ...
</dbp:regexp>
```

The `исходная строка` parameter defines the source string in which the search will be performed. The `expression` parameter sets the regular expression to search for.

If a substring matching the given regular expression is found in the source string,... to be continued
