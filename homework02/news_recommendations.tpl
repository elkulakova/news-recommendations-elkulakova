<!-- news_recommendations.tpl -->
<!DOCTYPE html>
<html>
    <head>
        <link rel="stylesheet" href="//cdnjs.cloudflare.com/ajax/libs/semantic-ui/2.2.12/semantic.min.css">
        <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.1.1/jquery.min.js"></script>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/semantic-ui/2.2.12/semantic.min.js"></script>
    </head>
    <body>
        <div class="ui container" style="padding-top: 10px;">
        <table class="ui celled table">
            <thead>
                <tr>
                    <th>Title</th>
                    <th>Author</th>
                    <th>Complexity</th>
                    <th>Label</th>
                </tr>
            </thead>
            <tbody>
                %for row in rows:
                <tr>
                    <td><a href="{{ row.url }}">{{ row.title }}</a></td>
                    <td>{{ row.author }}</td>
                    <td>{{ row.complexity }}</td>
                    % if row.label == 'good':
                        <td class="positive">
                            <span style="font-size: 1.2em;">🐱💚</span> Рекомендуем :*
                        </td>
                    % elif row.label == 'maybe':
                        <td class="warning">
                            <span style="font-size: 1.2em;">🧐🌀</span> Возможно, Вам будет интересно ;)
                        </td>
                    % else:
                        <td class="negative">
                            <span style="font-size: 1.2em;">😭💔</span> Не рекомендуем :(
                        </td>
                    % end
                </tr>
                %end
            </tbody>
            <tfoot class="full-width">
                <tr>
                    <th colspan="4">
                        <div class="ui right floated buttons">
                            <a href="/update_news" class="ui primary button">Больше новостей!</a>
                            <a href="/news" class="ui button">К разметке новостей</a>
                        </div>
                    </th>
                </tr>
            </tfoot>
        </table>
        </div>
    </body>
</html>
