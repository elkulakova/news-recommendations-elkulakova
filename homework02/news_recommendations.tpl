<!-- news_recommendations.tpl -->
<!DOCTYPE html>
<html>
    <head>
        <link rel="stylesheet" href="//cdnjs.cloudflare.com/ajax/libs/semantic-ui/2.2.12/semantic.min.css"></link>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/jquery/3.1.1/jquery.min.js"></script>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/semantic-ui/2.2.12/semantic.min.js"></script>

        <style>
            /* Кастомные стили для лейблов */
            .label-good {
                background-color: #e6f7e6 !important; /* Светло-зелёный */
                color: #2e7d32 !important;
                padding: 3px 8px;
                border-radius: 4px;
            }
            .label-maybe {
                background-color: #fff8e6 !important; /* Светло-жёлтый */
                color: #ff8f00 !important;
            }
            .label-never {
                background-color: #ffebee !important; /* Светло-красный */
                color: #c62828 !important;
            }
        </style>
    </head>

    <body>
        <div class="ui container" style="padding-top: 10px;">
        <table class="ui celled table">
            <thead>
                <th>Title</th>
                <th>Author</th>
                <th>Complexity</th>
                <th>Label</th>
            </thead>
            <tbody>
                %for row in rows:
                <tr>
                    <td><a href="{{ row.url }}">{{ row.title }}</a></td>
                    <td>{{ row.author }}</td>
                    <td>{{ row.complexity }}</td>
		            %if row.label == 'good':
                        <td class="label-good">Рекомендуем :*</td>
                    %elif row.label == 'maybe':
                        <td class="label-maybe">Возможно, Вам будет интересно ;)</td>
                    %else:
                        <td class="label-never">Не рекомендуем :(</td>
                    %endif
                </tr>
                %end
            </tbody>
            <tfoot class="full-width">
                <tr>
                    <th colspan="4">
                        <a href="/update_news" class="ui right floated small primary button">Больше новостей!</a>
                    </th>
                </tr>
            </tfoot>
        </table>
        </div>
    </body>
</html>
