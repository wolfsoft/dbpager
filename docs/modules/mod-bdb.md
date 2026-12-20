---
title: "The dbp_bdb module"
description: "This section describes the dbPager language extension module dbp_bdb, which provides access to data stores based on Oracle Berkeley DB."
---

> This section describes the dbPager language extension module dbp_bdb, which provides access to data stores based on Oracle Berkeley DB.

## Introduction {#overview}

A Berkeley DB store is a high-performance database. Unlike classical relational DBMSs, which imply using the SQL language for data operations, this store is based on the principle of organizing data as a "key-value" pair. Such a principle of data storage organization makes it possible to achieve impressive performance when it is necessary to store weakly structured data that can be identified by a unique name (key). This is currently a popular way of storing data in the web environment (NoSQL databases).

The `dbp_bdb` module, after being installed and registered in the system, provides the developer with several tags for working with Berkeley DB-based data stores. These tags are registered in the `http://dbpager.org.ru/schemas/dbp/3.0/bdb` namespace. Hereafter, when describing the module's tags, we will assume that the namespace alias is defined as `bdb.`.

Working with a store comes down to connecting to the store and retrieving or writing data by key, which is considered in detail below.

## Connecting to a data store {#storage}

To connect to a data store, the `bdb:storage` tag is used:

```
<bdb:storage href="имя файла" [id=имя]>
```

The required `href` parameter defines the name of the data store file.

The optional `id` parameter defines a synonym for the store name. It is used when it is necessary to work with several stores simultaneously. If the parameter is not defined, this connection to the store is considered the current default one.

If the store file specified by the href parameter does not exist, it will be created.

If the connection to the store is made successfully, all the tags nested in `bdb:storage` are executed; otherwise a program exception is raised.

!!! example "connecting to a data store"
    This example creates connections to two data stores — options.db and docs.db. It is assumed that the options.db store contains data about the default language — the pair "language.default"-"en" — and the docs.db store contains articles in various languages — the pairs "article.article.language"-"article text".
    Input:
    ```
    <bdb:storage href="../data/options.db">
      <bdb:storage id="docs" href="../data/docs.db">
        <dbp:var name="lang">
          <dbp:set name="lang">
            <bdb:get name="language.default"/>
          </dbp:set>
          <bdb:get name="article.index.{$lang}" storage="docs"/>
        </dbp:var>
      </bdb:storage>
    </bdb:storage>
    ```
    Output:
    ```
    <p>This is an article on english language</p>
    ```

## Retrieving data {#get}

To extract data from the store by key, the `bdb:get` tag is used:

```
<bdb:get name="ключ" [storage="имя"]>
```

The bdb:get tag must be nested in the bdb:storage tag.

The tag's required `name` parameter defines the name of the key with which the data in the store is associated.

The optional `storage` parameter defines a synonym for the name of the store from which the data will be extracted. If the parameter is not defined, the operation is considered to be performed in the default store (with an undefined id parameter).

On successful completion, all the nested tags are executed and a string with the value of the data pair found by key is placed in the output stream. In case of an error, a program exception is raised.

In the "connecting to a data store" example above, the use of the bdb:get tag to retrieve data from the store by the key "language.default" is demonstrated, after which the found key value (say, "en") is assigned to the lang variable. In the second case, the value found by the key "article.index.en" is written to the output stream, thus obtaining the result.

## Saving data {#set}

To add data to the store or edit existing data, the `bdb:set` tag is used:

```
<bdb:set name="ключ" [storage="имя"]>значение</bdb:set>
```

The bdb:set tag must be nested in the bdb:storage tag.

The tag's required `name` parameter defines the name of the key with which the data in the store is associated.

The optional `storage` parameter defines a synonym for the name of the store from which the data will be extracted. If the parameter is not defined, the operation is considered to be performed in the default store (with an undefined id parameter).

On successful completion of the tag, a new "key"-"data" pair is added to the store, where the value of the name parameter is used as the key and the content of the input stream formed by executing the nested tags is used as the associated data. If the store already contains data with the same key, the existing data is updated. In case of an error, a program exception is raised.

!!! example "Importing a text file into a data store"
    In this example, data from a text file is imported into the ../data/docs.db store in the format: `ключ1=значение ключ2=значение ... ключN=значение`
    First the file is read and assigned to the file variable. Then the content of the file variable is first split into lines, after which each line is split into a key=value pair, which are assigned to the key and value variables. After that, the data from these variables is written to the store.
    Input:
    ```
    <bdb:storage href="../data/docs.db">
      <dbp:var name="file">
        <dbp:set name="file">
          <dbp:read href="import.txt"/>
        </dbp:set>
        <dbp:split name="line" value="{$file}" separator="{byte(13)}">
          <dbp:split name="key,value" value="{$line}" separator="=">
            Import {$key}...{byte(13)}
            <bdb:set name="{$key}">{$value}</bdb:set>
          </dbp:split>
        </dbp:split>
      </dbp:var>
    </bdb:storage>
    ```
    Output:
    ```
    Import ключ1...
    Import ключ2...
    Import ключN...
    ```

## Searching for data {#find}

To search for data in the store by a given part of the key name, the `bdb:find` tag is used:

```
<bdb:find name="ключ" [storage="имя"]>
```

The bdb:find tag must be nested in the bdb:storage tag.

The tag's required `name` parameter defines the part of the key name with which the name of the data key in the store must begin.

The optional `storage` parameter defines a synonym for the name of the store from which the data will be extracted. If the parameter is not defined, the operation is considered to be performed in the default store (with an undefined id parameter).

During execution, "key"-"value" pairs are searched for with key names beginning with the string given by the `name` parameter. For each key found, the `key` and `value` variables are initialized with the key name and the data corresponding to that key, after which all the nested tags are executed. In case of an error, a program exception is raised.

!!! example "Data store dump"
    In this example, the entire content of the ../data/docs.db store is written to the output stream.
    Input:
    ```
    <bdb:storage href="../data/docs.db">
      <bdb:find name="">
        {$key}={$value}{byte(13)}
      </bdb:find>
    </bdb:storage>
    ```
    Output:
    ```
    ключ1=значение
    ключ2=значение
    ключN=значение
    ```

## Deleting data {#del}

To delete data from the store, the `bdb:delete` tag is used:

```
<bdb:delete name="ключ" [storage="имя"]>
```

The bdb:delete tag must be nested in the bdb:storage tag.

The tag's required `name` parameter defines the name of the key with which the data in the store is associated.

The optional `storage` parameter defines a synonym for the name of the store from which the data will be deleted. If the parameter is not defined, the operation is considered to be performed in the default store (with an undefined id parameter).

On successful completion, the data associated with the given key is deleted from the store, after which all the nested tags are executed. In case of an error, a program exception is raised.

## References {#references}

[Oracle Berkeley DB home page](http://www.oracle.com/database/berkeley-db/)

[NoSQL on Wikipedia](http://en.wikipedia.org/wiki/NoSQL)
