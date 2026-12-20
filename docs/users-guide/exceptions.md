---
title: "Program exceptions"
description: "This chapter describes the concept of error handling in dbPager scripts — program exceptions."
---

> This chapter describes the concept of error handling in dbPager scripts — program exceptions.

## Program exceptions {#overview}

During the execution of a dbPager script, a situation may arise in which the program's further behaviour is undefined because of an error. In this case we can speak of an exceptional situation arising.

When an exceptional situation occurs, script execution is suspended and a response describing the error is returned to the client that called the script.

If it is necessary to change the program's behaviour when a program exception occurs, you can catch the program exception and perform the necessary actions, continuing the normal execution of the script. It is also possible to raise exceptional situations yourself when logical errors occur during program execution, providing unified handling of both system and logical (user) errors.

## Handling exceptional situations {#exceptions}

To handle (catch) an exceptional situation, the `<dbp:try>` and `<dbp:catch>` tags are used. The fragment of code in which an exceptional situation must be caught is enclosed in the `<dbp:try>` tag. The `<dbp:catch>` tag is nested inside it, and the error-handling code is placed in it:

```
<dbp:try>
   [Программный код]
   <dbp:catch>
      [Код обработки ошибки]
   </dbp:catch>
</dbp:try>
```

Exception-handling tags can be nested. If an exceptional situation arises in the `<dbp:catch>` tag, program execution stops and control passes to the exceptional-situation handler at the previous nesting level:

```
<dbp:try>
   [Программный код]
   <dbp:try>
      [Программный код]
      <dbp:catch>
         [Код обработки ошибки]
         <dbp:throw message="you are not logged in"/>
      </dbp:catch>
   </dbp:try>
   <dbp:catch>
      [Код обработки ошибки]
   </dbp:catch>
</dbp:try>
```

When an exceptional situation occurs in the fragment of code enclosed in the `<dbp:try>` tag, the code nested in the `<dbp:catch>` tag is executed. The `<dbp:catch>` tag then automatically initializes the `error_message` variable, containing the text of the error message that arose during the exceptional situation.

The results of the code nested in `<dbp:try>` are returned to the client only if no exceptional situations occurred during its execution.

## Raising exceptional situations {#throw}

To raise an exceptional situation, the `<dbp:throw>` tag is used:

```
<dbp:throw message="текст"/>
```

The required `message` parameter must contain the error message text, which will be available as the `error_message` variable when handling the error in the code nested in the `catch` tag.

The following example demonstrates using the centralized error-handling capability with the exceptional-situation operation tags:

!!! example "Calculator"
    In this example we improve the calculator described in the "[Variables and expressions](../variables/#expressions)" section, adding the ability to check the correctness of user input, and also protecting the script from the possibility of the user calling [external functions](../variables/#expressions_operands) for security reasons.
    The calculator works as described in the "[Variables and expressions](../variables/#expressions)" section, except that if the user enters an incorrect expression for evaluation, execution of the tag that outputs the evaluation result (`<p>Результат: {{$expr}}</p>`) is interrupted and, instead, the code nested in the exceptional-situation catch tag `<dbp:catch>` runs — namely, outputting an error message. If the user enters an expression containing the "@" character, an exceptional situation is raised and the code nested in the `<dbp:catch>` tag runs as well.
    This example assumes that the user forgot the closing parenthesis in the expression "`(2 + 3)*2`" when entering it for evaluation.
    Input:
    ```
    <?xml version="1.0" encoding="UTF-8" ?>

    <!DOCTYPE dbp:module SYSTEM "http://dbpager.org.ru/shemas/dbp/3.0/module.dtd">

    <dbp:module xmlns:dbp="http://dbpager.org.ru/shemas/dbp/3.0"
     xmlns="http://www.w3.org/1999/xhtml">

       <html>
          <head><title>Калькулятор</title></head>
          <body>
             <dbp:try>
                <form method="post">
                   <p>Выражение:</p>
                   <input type="text" name="expr" value="{$expr}"/>
                   <input type="submit"/>
                </form>
                <dbp:switch test="{pos('@',$expr) > 0}">
                   <dbp:case match="1">
                      <dbp:throw message="вызов внешних функций не допускается"/>
                   </dbp:case>
                </dbp:switch>
                <p>Результат: {{$expr}}</p>
                <dbp:catch>
                   <p>В результате вычисления произошла ошибка "{$error_message}".</p>
                </dbp:catch>
             </dbp:try>
          </body>
       </html>

    </dbp:module>

    ```
    Output:
    ```
    <html>
       <head><title>Калькулятор</title></head>
       <body>
          <form method="post">
             <p>Выражение:</p>
             <input type="text" name="expr" value="(2 + 3*2"/>
             <input type="submit"/>
          </form>
          <p>В результате вычисления произошла ошибка: "invalid expression: ")" expected".</p>
       </body>
    </html>

    ```
