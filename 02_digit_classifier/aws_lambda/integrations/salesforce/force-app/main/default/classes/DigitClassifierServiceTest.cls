@IsTest
private class DigitClassifierServiceTest {
    private class Fake implements HttpCalloutMock {
        private Integer status;
        Fake(Integer status) {
            this.status = status;
        }
        public HttpResponse respond(HttpRequest request) {
            HttpResponse response = new HttpResponse();
            response.setStatusCode(status);
            response.setBody('{"digit": 7, "confidence": 0.99}');
            return response;
        }
    }

    @IsTest
    static void returnsDigit() {
        Test.setMock(HttpCalloutMock.class, new Fake(200));
        Map<String, Object> result = DigitClassifierService.predict('abc');
        Assert.areEqual(7, (Integer) result.get('digit'));
    }

    @IsTest
    static void reportsServerError() {
        Test.setMock(HttpCalloutMock.class, new Fake(500));
        try {
            DigitClassifierService.predict('abc');
            Assert.fail('Expected an error');
        } catch (AuraHandledException e) {
            Assert.isTrue(e.getMessage().contains('500'));
        }
    }

    @IsTest
    static void rejectsEmptyInput() {
        try {
            DigitClassifierService.predict('');
            Assert.fail('Expected an error');
        } catch (AuraHandledException e) {
            Assert.isTrue(e.getMessage().contains('No picture'));
        }
    }
}
