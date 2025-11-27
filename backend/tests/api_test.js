const chai = require("chai");
const chaiHttp = require("chai-http");
const app = require("../server"); // now works
const expect = chai.expect;

chai.use(chaiHttp);

describe("Sports Tournament Backend API Tests", () => {

  describe("GET /api/teams", () => {
    it("should return array of teams", (done) => {
      chai.request(app)
        .get("/api/teams")
        .end((err, res) => {
          expect(res).to.have.status(200);
          expect(res.body).to.be.an("array");
          done();
        });
    });
  });

});
